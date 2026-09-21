#ifndef ETHERCAT_SETUP_H
#define ETHERCAT_SETUP_H

#include <stdint.h>

int  ethercat_init(void);
void ethercat_shutdown(void);
void ethercat_receive_process(void);
void ethercat_queue_send(void);

uint8_t     *ethercat_domain_pd(void);
unsigned int ethercat_offset_a(void);
unsigned int ethercat_bit_a(void);
unsigned int ethercat_offset_b(void);
unsigned int ethercat_bit_b(void);

#endif
