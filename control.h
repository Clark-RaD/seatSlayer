#ifndef CONTROL_H
#define CONTROL_H

#include <stdint.h>

typedef enum {
    CMD_NONE = 0,
    CMD_START,
    CMD_STOP,
    CMD_RESET_COUNTER
} command_t;

typedef struct {
    volatile int        command;
    volatile int        is_running;
    volatile uint32_t   cycle_count;
} control_block_t;

void control_init(void);
control_block_t *control_get(void);

#endif