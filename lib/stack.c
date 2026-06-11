
#include <linux/list.h>
#include <linux/slab.h>
#include <linux/spinlock.h>

#include "kernel_stack.h"
#include "stack.h"

struct stack g_stack;

DEFINE_SPINLOCK(g_stack_lock);

void stack_init(void) {
  INIT_LIST_HEAD(&g_stack.elements);
  g_stack.size = 0;
}

void stack_clear(void) {
  struct stack_entry *entry, *tmp;

  list_for_each_entry_safe(entry, tmp, &g_stack.elements, list) {
    list_del(&entry->list);
    kfree(entry);
  }
  g_stack.size = 0;
}
