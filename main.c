#include <stdio.h>
#include <stdlib.h>
#include <signal.h>
#include <string.h>
#include <errno.h>
#include <time.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sched.h>

#include <ecrt.h>

#include "config.h"
#include "ethercat_setup.h"
#include "sequence.h"
#include "control.h"

static volatile sig_atomic_t running = 1;

static void signal_handler(int sig)
{
    (void)sig;
    running = 0;
}

static void stack_prefault(void)
{
    unsigned char dummy[8192];
    memset(dummy, 0, sizeof(dummy));
}

int main(void)
{
    struct timespec wakeup_time;
    int ret;

    signal(SIGINT,  signal_handler);
    signal(SIGTERM, signal_handler);

    /* ---- EtherCAT setup ---- */
    if (ethercat_init() != 0) {
        return 1;
    }

    /* ---- Sequence setup ---- */
    control_init();
    control_get()->command = CMD_START;
    sequence_init();

    /* ---- Real-time preparation ---- */
    if (mlockall(MCL_CURRENT | MCL_FUTURE) == -1) {
        fprintf(stderr, "WARNING: mlockall() failed: %s\n", strerror(errno));
    }
    stack_prefault();

    {
        struct sched_param param = {0};
        param.sched_priority = sched_get_priority_max(SCHED_FIFO);
        if (sched_setscheduler(0, SCHED_FIFO, &param) == -1) {
            fprintf(stderr, "WARNING: sched_setscheduler() failed: %s\n",
                    strerror(errno));
        } else {
            printf("Using SCHED_FIFO priority %d\n", param.sched_priority);
        }
    }

    printf("Starting cyclic task (1 ms). Press Ctrl+C to stop.\n\n");

    clock_gettime(CLOCK_MONOTONIC, &wakeup_time);
    wakeup_time.tv_sec += 1;

    /* ---- Main real-time loop ---- */
    while (running) {
        ret = clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &wakeup_time, NULL);
        if (ret) {
            if (ret == EINTR) continue;
            fprintf(stderr, "clock_nanosleep: %s\n", strerror(ret));
            break;
        }

        /* 1. Receive + process */
        ethercat_receive_process();

        /* 2. Update sequence state machine */
        sequence_update();

        /* 3. Write outputs */
        {
            int a, b;
            sequence_get_outputs(&a, &b);

            EC_WRITE_BIT(ethercat_domain_pd() + ethercat_offset_a(),
                         ethercat_bit_a(), a);
            EC_WRITE_BIT(ethercat_domain_pd() + ethercat_offset_b(),
                         ethercat_bit_b(), b);
        }

        /* 4. Queue + send */
        ethercat_queue_send();

        /* 5. Next cycle */
        wakeup_time.tv_nsec += PERIOD_NS;
        while (wakeup_time.tv_nsec >= NSEC_PER_SEC) {
            wakeup_time.tv_nsec -= NSEC_PER_SEC;
            wakeup_time.tv_sec++;
        }
    }

    /* ---- Clean shutdown: turn both outputs OFF ---- */
    printf("\nShutting down – setting both channels OFF...\n");

    ethercat_receive_process();
    EC_WRITE_BIT(ethercat_domain_pd() + ethercat_offset_a(), ethercat_bit_a(), 0);
    EC_WRITE_BIT(ethercat_domain_pd() + ethercat_offset_b(), ethercat_bit_b(), 0);
    ethercat_queue_send();
    usleep(10000);

    ethercat_shutdown();
    printf("Done.\n");

    return 0;
}