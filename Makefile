CC      = gcc
CFLAGS  = -Wall -O2 -Iinclude
LDFLAGS = -lethercat -lpthread -lrt

TARGET  = wago_io
OBJS    = src/wago_io.o src/ethercat_setup.o

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) -o $@ $^ $(LDFLAGS)

src/%.o: src/%.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(TARGET)
