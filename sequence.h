#ifndef SEQUENCE_H
#define SEQUENCE_H

typedef enum {
    SEQ_IDLE,
    SEQ_A_ON,
    SEQ_PAUSE_1,
    SEQ_B_ON,
    SEQ_PAUSE_2
} sequence_state_t;

void sequence_init(void);
void sequence_update(void);
void sequence_get_outputs(int *channel_a, int *channel_b);
sequence_state_t sequence_get_state(void);

#endif /* SEQUENCE_H */