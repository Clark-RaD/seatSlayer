#ifndef CONFIG_H
#define CONFIG_H

/* EtherCAT slave identification */
#define MASTER_INDEX        0
#define VENDOR_ID           0x00000021      /* WAGO */
#define PRODUCT_CODE        0x07500354      /* 750-354 */
#define SLAVE_ALIAS         0
#define SLAVE_POSITION      0

/* Timing */
#define PERIOD_NS           1000000L                    /* 1 ms */
#define NSEC_PER_SEC        1000000000L
#define FREQUENCY           (NSEC_PER_SEC / PERIOD_NS)  /* 1000 Hz */

#define MS_TO_CYCLES(ms)    ((ms) * (FREQUENCY / 1000))

/* Sequence durations in milliseconds */
#define DURATION_A_ON_MS    3000
#define DURATION_PAUSE_MS   3000
#define DURATION_B_ON_MS    3000

#define DURATION_A_ON       MS_TO_CYCLES(DURATION_A_ON_MS)
#define DURATION_PAUSE      MS_TO_CYCLES(DURATION_PAUSE_MS)
#define DURATION_B_ON       MS_TO_CYCLES(DURATION_B_ON_MS)

#endif /* CONFIG_H */