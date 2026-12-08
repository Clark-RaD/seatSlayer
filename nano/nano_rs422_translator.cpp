// Actuator Hall Inputs (Hardware Interrupt Pins on Uno R3 / 5V Nano)
const uint8_t HALL_A_IN = 2; // PORTD bit 2 (PD2)
const uint8_t HALL_B_IN = 3; // PORTD bit 3 (PD3)

// Differential RS-422 Outputs to WAGO 750-631/000-004
const uint8_t WAGO_A_OUT     = 4; // PORTD bit 4 (PD4)
const uint8_t WAGO_A_INV_OUT = 5; // PORTD bit 5 (PD5)
const uint8_t WAGO_B_OUT     = 6; // PORTD bit 6 (PD6)
const uint8_t WAGO_B_INV_OUT = 7; // PORTD bit 7 (PD7)

void updateOutputs() {
  // Read current state of Pin 2 (A) and Pin 3 (B) directly from PIND register
  uint8_t stateA = (PIND >> PD2) & 0x01;
  uint8_t stateB = (PIND >> PD3) & 0x01;

  // Build output mask for Pins 4, 5, 6, 7 while preserving Pins 0..3
  uint8_t outBits = 0;

  if (stateA) {
    outBits |= (1 << PD4); // A  = HIGH (5V)
  } else {
    outBits |= (1 << PD5); // /A = HIGH (5V)
  }

  if (stateB) {
    outBits |= (1 << PD6); // B  = HIGH (5V)
  } else {
    outBits |= (1 << PD7); // /B = HIGH (5V)
  }

  // Atomically update Pins 4-7 in one clock cycle
  PORTD = (PORTD & 0x0F) | outBits;
}

void setup() {
  // Enable internal pull-up resistors for open-collector (NPN) Hall sensors
  pinMode(HALL_A_IN, INPUT_PULLUP);
  pinMode(HALL_B_IN, INPUT_PULLUP);

  // Set differential output pins
  pinMode(WAGO_A_OUT, OUTPUT);
  pinMode(WAGO_A_INV_OUT, OUTPUT);
  pinMode(WAGO_B_OUT, OUTPUT);
  pinMode(WAGO_B_INV_OUT, OUTPUT);

  // Set initial output state to match resting Hall sensor state
  updateOutputs();

  // Trigger immediately on any rising or falling edge
  attachInterrupt(digitalPinToInterrupt(HALL_A_IN), updateOutputs, CHANGE);
  attachInterrupt(digitalPinToInterrupt(HALL_B_IN), updateOutputs, CHANGE);
}

void loop() {
  // Everything runs in hardware interrupts; main loop remains free
}
