/*
 * EtherCAT calls for the WAGO 750-354.
 *
 * wago_io.c is the only caller. Python does not include this file.
 * Offsets stay in ethercat_setup.c. This header only exposes the
 * operations the 1 ms cycle needs.
 *
 * DO_COUNT is the number of registered outputs. out[0] is 0x7000:01
 * and out[7] is 0x7000:08. On this module that is not letter order:
 *
 *   01=A  02=E  03=B  04=F  05=C  06=G  07=D  08=H
 *
 * DI_COUNT is the number of registered inputs on the 750-430.
 * di_raw[0] is 0x6010:01. di_raw[7] is 0x6010:08.
 *
 * The 750-631 incremental encoder is registered separately.
 * enc_ctrl / enc_set_val are written; enc_status / enc_raw_count are read.
 */

#ifndef ETHERCAT_SETUP_H
#define ETHERCAT_SETUP_H

#include <stdint.h>

#define DO_COUNT 8
#define DI_COUNT 8

/* Request the master, configure the coupler, register the I/O. */
int ethercat_init(void);

/* Release the master. Safe to call if init failed. */
void ethercat_shutdown(void);

/* Receive the latest frame and decode it into the domain. */
void ethercat_receive_process(void);

/* Queue the domain and send the frame. Call after writing outputs. */
void ethercat_queue_send(void);

/* Process image for this domain. Valid after a successful init. */
uint8_t *ethercat_domain_pd(void);

/*
 * Address of one registered output. index 0 is 0x7000:01.
 * wago_io should prefer ethercat_write_outputs().
 */
unsigned int ethercat_do_offset(int index);
unsigned int ethercat_do_bit(int index);

/*
 * Write bits[0] through bits[7] to subindex 01 through 08.
 * bits[i] is 0 or 1. This function does not know actuator names.
 */
void ethercat_write_outputs(const uint8_t *bits);

/*
 * Read the registered inputs into bits[0] through bits[7].
 * bits[i] is 0 or 1. This function does not know sensor names.
 */
void ethercat_read_inputs(uint8_t *bits);

/*
 * 750-631 Channel 1.
 * ctrl bit 2 (0x04) loads set_val into the counter.
 * status and raw_count come from the TxPDO.
 */
void ethercat_write_encoder(uint8_t ctrl, uint16_t set_val);
void ethercat_read_encoder(uint8_t *status, uint16_t *raw_count);

#endif