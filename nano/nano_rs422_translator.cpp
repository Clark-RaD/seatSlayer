// Hall -> RS-422 translator, FILTERED (debounced) build.  NOT compiled or run
// on hardware by the author -- flash it and check the serial output.
//
// Hall A/B in on D2/D3, A, /A, B, /B out on D4..D7 (same pins as before).
// Instead of reacting to every pin-change interrupt, this polls the two inputs
// and only accepts a new level after it has stayed the same for STABLE_US.
// Chatter shorter than that is ignored and counted in "glitch".
//
// Serial 115200, row every 250 ms:  pos fwd rev invalid glitch dpos A B
// Send 'r' to zero the counters.
//
// Tuning: STABLE_US must be shorter than the real gap between A and B edges
// (about 400 us at the fastest, so 100-200 is safe) and longer than the chatter.
// If "glitch" stays 0 and the WAGO still undercounts, noise is not the cause.

#include <Arduino.h>

#define STABLE_US 150UL

// Set to 1 to swap the A and B outputs, which reverses the count direction the
// 750-631 sees. Use it if extend counts negative in the WAGO.
#define SWAP_AB 1

int32_t  posX4 = 0;
uint32_t fwdCount = 0, revCount = 0, invalidCount = 0, glitchCount = 0;

// Index (prev<<2)|new, A is bit 1, B is bit 0. +1 fwd, -1 rev, 2 invalid.
static const int8_t QDEC[16] = {
   0, -1, +1,  2,
  +1,  0,  2, -1,
  -1,  2,  0, +1,
   2, +1, -1,  0
};

static inline void setPair(uint8_t hiPin, uint8_t loPin, bool level) {
  uint8_t mask = _BV(hiPin) | _BV(loPin);
  PORTD = (PORTD & ~mask) | (level ? _BV(hiPin) : _BV(loPin));
}

// Channel 0 is the D2 input, channel 1 the D3 input.
static inline void driveCh(uint8_t ch, uint8_t level) {
#if SWAP_AB
  if (ch == 0) setPair(PD6, PD7, level); else setPair(PD4, PD5, level);
#else
  if (ch == 0) setPair(PD4, PD5, level); else setPair(PD6, PD7, level);
#endif
}

static uint8_t stableLvl[2];     // accepted level of A (0) and B (1)
static uint8_t candLvl[2];       // last raw level seen
static uint32_t candSince[2];    // when the raw level last changed
static uint8_t prevState;

static inline uint8_t rawLevel(uint8_t ch) {
  return (PIND >> (ch == 0 ? PD2 : PD3)) & 1;
}

void setup() {
  DDRD |= 0xF0;
  DDRD &= ~(_BV(PD2) | _BV(PD3));
  PORTD |= _BV(PD2) | _BV(PD3);          // internal pull-ups; add 2.2k-4.7k external

  uint32_t now = micros();
  for (uint8_t c = 0; c < 2; c++) {
    stableLvl[c] = candLvl[c] = rawLevel(c);
    candSince[c] = now;
  }
  driveCh(0, stableLvl[0]);
  driveCh(1, stableLvl[1]);
  prevState = (stableLvl[0] << 1) | stableLvl[1];

  Serial.begin(115200);
  Serial.println(F("hall translator FILTERED: pos fwd rev invalid glitch dpos/250ms A B"));
}

static void poll() {
  uint32_t now = micros();
  for (uint8_t c = 0; c < 2; c++) {
    uint8_t v = rawLevel(c);
    if (v != candLvl[c]) {
      if (v == stableLvl[c]) glitchCount++;   // went back before being accepted
      candLvl[c] = v;
      candSince[c] = now;
    } else if (v != stableLvl[c] && (uint32_t)(now - candSince[c]) >= STABLE_US) {
      stableLvl[c] = v;
      driveCh(c, v);
      uint8_t s = (stableLvl[0] << 1) | stableLvl[1];
      int8_t t = QDEC[(prevState << 2) | s];
      if (t == 2) invalidCount++;
      else if (t > 0) { fwdCount++; posX4++; }
      else if (t < 0) { revCount++; posX4--; }
      prevState = s;
    }
  }
}

void loop() {
  static uint32_t last = 0;
  static int32_t lastPos = 0;

  poll();

  if (Serial.available() && Serial.read() == 'r') {
    posX4 = 0; fwdCount = revCount = invalidCount = glitchCount = 0; lastPos = 0;
  }

  if (millis() - last >= 250) {
    last += 250;
    Serial.print(posX4);        Serial.print(' ');
    Serial.print(fwdCount);     Serial.print(' ');
    Serial.print(revCount);     Serial.print(' ');
    Serial.print(invalidCount); Serial.print(' ');
    Serial.print(glitchCount);  Serial.print(' ');
    Serial.print(posX4 - lastPos); Serial.print(' ');
    Serial.print(stableLvl[0]); Serial.print(' ');
    Serial.println(stableLvl[1]);
    lastPos = posX4;
  }
}
