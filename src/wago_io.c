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
    (void)sig;
    keep_running = 0;
}

static struct wago_shm *shm_create(void)
{
    int fd = shm_open(WAGO_SHM_NAME, O_CREAT | O_RDWR, 0666);
    if (fd < 0) {
        perror("shm_open");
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

static void apply_outputs(uint8_t *pd, int a, int b)
{
    EC_WRITE_BIT(pd + ethercat_offset_a(), ethercat_bit_a(), a ? 1 : 0);
    EC_WRITE_BIT(pd + ethercat_offset_b(), ethercat_bit_b(), b ? 1 : 0);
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

    if (mlockall(MCL_CURRENT | MCL_FUTURE) == -1) {
        fprintf(stderr, "WARNING: mlockall: %s\n", strerror(errno));
    }

    {
        struct sched_param param = {0};
        param.sched_priority = sched_get_priority_max(SCHED_FIFO);
        if (sched_setscheduler(0, SCHED_FIFO, &param) == -1) {
            fprintf(stderr, "WARNING: SCHED_FIFO: %s\n", strerror(errno));
        }
    }

    printf("wago_io running. Shared memory %s  size %zu\n",
           WAGO_SHM_NAME, sizeof(struct wago_shm));
    printf("Waiting for Python (cli.py). Ctrl+C to stop.\n");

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

        uint8_t a = shm->out_a;
        uint8_t b = shm->out_b;

        /* Safety: never energize both directions. */
        if (a && b) {
            a = 0;
            b = 0;
        }

        /* STOP or no RUN command: force off. */
        if (shm->command != CMD_RUN) {
            a = 0;
            b = 0;
            shm->running = 0;
        } else {
            shm->running = 1;
        }

        apply_outputs(ethercat_domain_pd(), a, b);
        shm->applied_a = a;
        shm->applied_b = b;
        shm->cycle_seq++;
        shm->error = 0;

        ethercat_queue_send();

        wakeup.tv_nsec += PERIOD_NS;
        while (wakeup.tv_nsec >= NSEC_PER_SEC) {
            wakeup.tv_nsec -= NSEC_PER_SEC;
            wakeup.tv_sec++;
        }
    }

    printf("\nShutting down: outputs OFF\n");
    ethercat_receive_process();
    apply_outputs(ethercat_domain_pd(), 0, 0);
    if (shm) {
        shm->out_a = 0;
        shm->out_b = 0;
        shm->applied_a = 0;
        shm->applied_b = 0;
        shm->running = 0;
        shm->command = CMD_STOP;
    }
    ethercat_queue_send();
    usleep(10000);

    ethercat_shutdown();
    if (shm) {
        munmap(shm, sizeof(struct wago_shm));
    }
    /* Leave the object so Python can still open it next time; unlink optional. */
    return 0;
}
