/*
 * 1 ms EtherCAT cycle for the WAGO 750-354.
 *
 * This process creates /dev/shm/wago_io and is the only writer of the
 * coupler. Python writes out[] and command. This file copies out[] to
 * the eight registered terminals once per cycle, then records what it
 * wrote in applied[]. It also copies the eight registered inputs into
 * di_raw[] so Python can see them.
 *
 * out[0] is 0x7000:01. out[7] is 0x7000:08. On this module that is not
 * letter order: 01=A 02=E 03=B 04=F 05=C 06=G 07=D 08=H. This file does
 * not know those letters. ethercat_setup.c owns the offsets.
 *
 * CMD_STOP forces every terminal off, whatever out[] says. There is no
 * "both directions" interlock here. Two cylinders may extend at once.
 * funct.py clears the opposite terminal of a single cylinder.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <signal.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sched.h>

#include <ecrt.h>

#include "config.h"
#include "ethercat_setup.h"
#include "io_shm.h"

static volatile sig_atomic_t keep_running = 1;
static struct wago_shm *shm = NULL;

static void on_signal(int sig)
{
    /* Ctrl-C and kill ask the cycle to finish, then shut down. */
    (void)sig;
    keep_running = 0;
}

static struct wago_shm *shm_create(void)
{
    /*
     * Create the whiteboard Python opens. Zero it, stamp the magic and
     * version, and start in STOP so the outputs are off until Python
     * sends CMD_RUN. A version mismatch is Python's job to reject.
     */
    int fd = shm_open(WAGO_SHM_NAME, O_CREAT | O_RDWR, 0666);
    if (fd < 0) {
        perror("shm_open");
        return NULL;
    }

    // Override umask so non-root Python processes can read/write
    if (fchmod(fd, 0666) < 0) {
        perror("fchmod");
        close(fd);
        return NULL;
    }

    if (ftruncate(fd, (off_t)sizeof(struct wago_shm)) < 0) {
        perror("ftruncate");
        close(fd);
        return NULL;
    }

    void *p = mmap(NULL, sizeof(struct wago_shm),
                   PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    if (p == MAP_FAILED) {
        perror("mmap");
        return NULL;
    }

    struct wago_shm *s = p;
    memset(s, 0, sizeof(*s));
    s->magic   = WAGO_SHM_MAGIC;
    s->version = WAGO_SHM_VERSION;
    s->command = CMD_STOP;
    return s;
}

static void outputs_for_this_cycle(uint8_t *bits)
{
    /*
     * Decide the eight bits for this cycle. STOP, or any command other
     * than RUN, forces them off and clears running. RUN copies the
     * request Python wrote. bits is DO_COUNT long.
     */
    if (shm->command != CMD_RUN) {
        memset(bits, 0, DO_COUNT);
        shm->running = 0;
        return;
    }
    memcpy(bits, shm->out, DO_COUNT);
    shm->running = 1;
}

int main(void)
{
    struct timespec wakeup;

    signal(SIGINT, on_signal);
    signal(SIGTERM, on_signal);

    shm = shm_create();
    if (!shm) {
        return 1;
    }

    if (ethercat_init() != 0) {
        shm->error = 1;
        return 1;
    }

    /* Keep pages resident. Missed cycles matter more than RAM. */
    if (mlockall(MCL_CURRENT | MCL_FUTURE) == -1) {
        fprintf(stderr, "WARNING: mlockall: %s\n", strerror(errno));
    }

    /* Realtime scheduling. A warning, not a failure, so it still runs. */
    {
        struct sched_param param = {0};
        param.sched_priority = sched_get_priority_max(SCHED_FIFO);
        if (sched_setscheduler(0, SCHED_FIFO, &param) == -1) {
            fprintf(stderr, "WARNING: SCHED_FIFO: %s\n", strerror(errno));
        }
    }

    printf("wago_io running. Shared memory %s  size %zu\n",
           WAGO_SHM_NAME, sizeof(struct wago_shm));
    printf("Waiting for Python. Ctrl-C to stop.\n");

    clock_gettime(CLOCK_MONOTONIC, &wakeup);
    wakeup.tv_sec += 1;

    while (keep_running) {
        int rc = clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &wakeup, NULL);
        if (rc) {
            if (rc == EINTR) {
                continue;
            }
            fprintf(stderr, "clock_nanosleep: %s\n", strerror(rc));
            break;
        }

        ethercat_receive_process();

        /* Inputs first, so Python sees the frame we just received. */
        uint8_t inputs[DI_COUNT];
        ethercat_read_inputs(inputs);
        memcpy(shm->di_raw, inputs, DI_COUNT);

        /* Encoder: copy status and raw count into shared memory.
        * Python unwraps the 16-bit counter. If Python set the control
        * bit, write the preset before we queue the frame. */
        uint8_t enc_status = 0;
        uint16_t enc_raw = 0;
        ethercat_read_encoder(&enc_status, &enc_raw);
        shm->enc_status = enc_status;
        shm->enc_raw_count = enc_raw;

        if (shm->enc_ctrl & 0x04) {
            ethercat_write_encoder(shm->enc_ctrl, shm->enc_set_val);
        }

        uint8_t bits[DO_COUNT];
        outputs_for_this_cycle(bits);
        ethercat_write_outputs(bits);
        memcpy(shm->applied, bits, DO_COUNT);
        shm->cycle_seq++;
        shm->error = 0;

        ethercat_queue_send();

        wakeup.tv_nsec += PERIOD_NS;
        while (wakeup.tv_nsec >= NSEC_PER_SEC) {
            wakeup.tv_nsec -= NSEC_PER_SEC;
            wakeup.tv_sec++;
        }
    }

    /*
     * One last frame with every terminal off, then release the master.
     * The shared-memory object is left in place so Python can still open
     * it. Unlink it by hand if you want it gone.
     */
    printf("\nShutting down: outputs OFF\n");
    ethercat_receive_process();
    uint8_t off[DO_COUNT] = {0};
    ethercat_write_outputs(off);
    if (shm) {
        memset(shm->out, 0, DO_COUNT);
        memset(shm->applied, 0, DO_COUNT);
        shm->enc_ctrl = 0;
        shm->enc_set_val = 0;
        shm->running = 0;
        shm->command = CMD_STOP;
    }
    ethercat_queue_send();
    usleep(10000);

    ethercat_shutdown();
    if (shm) {
        munmap(shm, sizeof(struct wago_shm));
    }
    return 0;
}