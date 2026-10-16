CC      = gcc
CFLAGS  = -Wall -O2 -Iinclude
CFLAGS += -I/opt/etherlab/include
LDFLAGS = -lethercat -lpthread -lrt
LDFLAGS += -L/opt/etherlab/lib -lethercat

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
