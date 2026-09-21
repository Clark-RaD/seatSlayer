#ifndef IO_SHM_H
#define IO_SHM_H

#include <stdint.h>

/*
 * Shared-memory contract between:
 *   C   process  wago_io     (1 ms EtherCAT cycle)
 *   Python process cli.py    (sequence + future GUI)
 *
 * Layout must stay identical on both sides.
 * When you add a field, bump WAGO_SHM_VERSION and update python/wago_shm.py.
 */

#define WAGO_SHM_NAME     "/wago_io"
#define WAGO_SHM_MAGIC    0x5741474Fu   /* 'WAGO' */
#define WAGO_SHM_VERSION  1

enum wago_command {
    CMD_NONE = 0,
    CMD_RUN  = 1,   /* allow requested outputs */
    CMD_STOP = 2    /* force both outputs off */
};

struct wago_shm {
    uint32_t magic;
    uint32_t version;

    /* C increments once per 1 ms cycle. Python can detect a live I/O engine. */
    uint32_t cycle_seq;

    /* Python writes, C reads. */
    uint32_t command;

    /* C writes: 1 if outputs are being applied (RUN and no fault). */
    uint32_t running;

    /* C writes: 0 = ok, nonzero = fault code. */
    uint32_t error;

    /* Requested outputs. Python writes. C applies after safety. */
    uint8_t  out_a;
    uint8_t  out_b;

    /* Last values C actually wrote to the coupler. Python reads. */
    uint8_t  applied_a;
    uint8_t  applied_b;

    uint8_t  _pad0[4];

    /* Reserved for later modules (750-455 etc.). C copies raw PDOs here. */
    uint16_t ai_raw[8];
    uint8_t  di_raw[8];

    /* Python increments ~10 Hz. C may use this later as a heartbeat. */
    uint32_t heartbeat_py;
};

#endif
