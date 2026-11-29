/*
 * Shared-memory contract between:
 *   wago_io     the 1 ms EtherCAT cycle
 *   wago_shm.py the Python view of these same bytes
 *
 * Both sides must match this layout. When a field is added or resized,
 * bump WAGO_SHM_VERSION and update wago_shm.py in the same change.
 * A version mismatch is rejected by Python before a bit is written.
 *
 * out[0] is 0x7000:01. out[7] is 0x7000:08. On this module that is not
 * letter order:
 *
 *   01=A  02=E  03=B  04=F  05=C  06=G  07=D  08=H
 *
 * Python names those terminals do1_a through do1_h. This header does
 * not. It only holds the eight bytes, in subindex order.
 *
 * The 750-631 incremental encoder occupies the four fields at the end
 * of the struct. C writes status and raw count. Python writes the
 * control byte and the preset value when it wants to zero the counter.
 */

#ifndef IO_SHM_H
#define IO_SHM_H

#include <stdint.h>

#define WAGO_SHM_NAME     "/wago_io"
#define WAGO_SHM_MAGIC    0x5741474Fu   /* 'WAGO' */
#define WAGO_SHM_VERSION  3
#define WAGO_DO_COUNT     8

enum wago_command {
    CMD_NONE = 0,
    CMD_RUN  = 1,   /* apply out[] */
    CMD_STOP = 2    /* force every terminal off */
};

struct wago_shm {
    uint32_t magic;
    uint32_t version;

    /* C increments once per 1 ms cycle. Python detects a live engine. */
    uint32_t cycle_seq;

    /* Python writes, C reads. */
    uint32_t command;

    /* C writes: 1 while command is CMD_RUN. */
    uint32_t running;

    /* C writes: 0 = ok, nonzero = fault code. */
    uint32_t error;

    /* Requested outputs. Python writes. C applies on CMD_RUN.
     * Index 0 is subindex 01. Index 7 is subindex 08. */
    uint8_t  out[WAGO_DO_COUNT];

    /* Last values C wrote to the coupler. Python reads. */
    uint8_t  applied[WAGO_DO_COUNT];

    /* Reserved for later modules. C copies raw PDOs here. */
    uint16_t ai_raw[8];
    uint8_t  di_raw[8];

    /* 750-631 Incremental Encoder TxPDO (C writes, Python reads). */
    uint8_t  enc_status;
    uint8_t  enc_pad;
    uint16_t enc_raw_count;

    /* 750-631 Incremental Encoder RxPDO (Python writes, C applies).
     * Bit 2 (0x04) of enc_ctrl loads enc_set_val into the counter. */
    uint8_t  enc_ctrl;
    uint8_t  enc_ctrl_pad;
    uint16_t enc_set_val;

    /* Python increments. C may use this later as a heartbeat. */
    uint32_t heartbeat_py;
};

#endif