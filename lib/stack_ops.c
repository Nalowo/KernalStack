#include <linux/list.h>
#include <linux/slab.h>

#include "kernel_stack.h"
#include "stack.h"
#include "stack_ops.h"

int stack_push(int value) {
  struct stack_entry *entry;

  entry = kmalloc(sizeof(*entry), GFP_KERNEL);
  if (!entry)
    return STACK_NOMEM;
  entry->data = value;
  list_add(&entry->list, &g_stack.elements);
  g_stack.size++;
  return STACK_OK;
}

int stack_pop(int *out) {
  struct stack_entry *entry;

  if (!out)
    return STACK_INVALID;

  if (stack_is_empty())
    return STACK_EMPTY;

  entry = list_first_entry(&g_stack.elements, struct stack_entry, list);
  *out = entry->data;
  list_del(&entry->list);
  kfree(entry);
  g_stack.size--;
  return STACK_OK;
}

int stack_peek(int *out) {
  struct stack_entry *entry;

  if (!out)
    return STACK_INVALID;

  if (stack_is_empty())
    return STACK_EMPTY;

  entry = list_first_entry(&g_stack.elements, struct stack_entry, list);
  *out = entry->data;
  return STACK_OK;
}

int stack_is_empty(void) { return list_empty(&g_stack.elements) ? 1 : 0; }

int stack_size(void) { return g_stack.size; }
