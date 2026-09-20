CC       = gcc
CFLAGS   = -Wall -O2 -I.
LDFLAGS  = -lethercat -lpthread -lrt

TARGET   = wago_control
OBJS     = main.o ethercat_setup.o sequence.o control.o

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) -o $@ $^ $(LDFLAGS)

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(TARGET)