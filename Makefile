KDIR ?= /lib/modules/$(shell uname -r)/build
PWD  := $(shell pwd)
BUILD := $(abspath build)

all:
	$(MAKE) -C $(KDIR) M=$(PWD) MO=$(BUILD) modules

clean:
	$(MAKE) -C $(KDIR) M=$(PWD) MO=$(BUILD) clean

load: all
	sudo insmod $(BUILD)/kernel_stack.ko

unload:
	sudo rmmod kernel_stack

check:
	sudo python3 check.py --ko $(BUILD)/kernel_stack.ko

format:
	clang-format -i $(PWD)/src/*.c
	clang-format -i $(PWD)/lib/*.c
	clang-format -i $(PWD)/lib/inc/*.h
	clang-format -i $(PWD)/inc/*.h

.PHONY: all clean load unload format check
