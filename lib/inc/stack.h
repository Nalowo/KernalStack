#ifndef STACK_H
#define STACK_H

#include <linux/list.h>

struct stack {
  struct list_head elements;
  int size;
};

struct stack_entry {
  struct list_head list;
  int data;
};

extern struct stack g_stack;

void stack_init(void);
void stack_clear(void);

#endif /* STACK_H */
