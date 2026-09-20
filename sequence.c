#include "sequence.h"
#include "control.h"
#include "config.h"

#include <stdio.h>

static sequence_state_t state = SEQ_IDLE;
static unsigned int cycle_counter = 0;

void sequence_init(void)
{
    state = SEQ_IDLE;
    cycle_counter = 0;
}

void sequence_update(void)
{
    control_block_t *ctrl = control_get();

    /* ----- Handle commands from GUI / main ----- */
    if (ctrl->command == CMD_START) {
        if (!ctrl->is_running) {
            state = SEQ_A_ON;
            cycle_counter = 0;
            ctrl->is_running = 1;
            printf("Sequence STARTED\n");
        }
        ctrl->command = CMD_NONE;
    }
    else if (ctrl->command == CMD_STOP) {
        state = SEQ_IDLE;
        ctrl->is_running = 0;
        printf("Sequence STOPPED\n");
        ctrl->command = CMD_NONE;
    }
    else if (ctrl->command == CMD_RESET_COUNTER) {
        ctrl->cycle_count = 0;
        printf("Cycle counter RESET\n");
        ctrl->command = CMD_NONE;
    }

    /* If sequence is not running, force idle and exit */
    if (!ctrl->is_running) {
        state = SEQ_IDLE;
        return;
    }

    /* ----- Normal sequence progression ----- */
    cycle_counter++;

    switch (state) {

    case SEQ_A_ON:
        if (cycle_counter >= DURATION_A_ON) {
            state = SEQ_PAUSE_1;
            cycle_counter = 0;
        }
        break;

    case SEQ_PAUSE_1:
        if (cycle_counter >= DURATION_PAUSE) {
            state = SEQ_B_ON;
            cycle_counter = 0;
        }
        break;

    case SEQ_B_ON:
        if (cycle_counter >= DURATION_B_ON) {
            state = SEQ_PAUSE_2;
            cycle_counter = 0;
        }
        break;

    case SEQ_PAUSE_2:
        if (cycle_counter >= DURATION_PAUSE) {
            state = SEQ_A_ON;
            cycle_counter = 0;
            ctrl->cycle_count++;          /* one full cycle completed */
            printf("Cycle %u completed\n", ctrl->cycle_count);
        }
        break;

    case SEQ_IDLE:
    default:
        break;
    }
}

void sequence_get_outputs(int *channel_a, int *channel_b)
{
    *channel_a = (state == SEQ_A_ON) ? 1 : 0;
    *channel_b = (state == SEQ_B_ON) ? 1 : 0;
}

sequence_state_t sequence_get_state(void)
{
    return state;
}