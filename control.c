#include "control.h"

static control_block_t ctrl = {0};

void control_init(void)
{
    ctrl.command     = CMD_NONE;
    ctrl.is_running  = 0;
    ctrl.cycle_count = 0;
}

control_block_t *control_get(void)
{
    return &ctrl;
}