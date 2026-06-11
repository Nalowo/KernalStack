#include <linux/device.h>
#include <linux/kernel.h>
#include <linux/kobject.h>
#include <linux/string.h>
#include <linux/sysfs.h>

#include "kernel_stack.h"
#include "stack.h"
#include "stack_ops.h"

static struct kobject *stack_kobj;

static ssize_t push_store(struct kobject *kobj, struct kobj_attribute *attr,
                          const char *buf, size_t count) {
  int value, ret;

  if (kstrtoint(buf, 10, &value))
    return -EINVAL;
  ret = stack_push(value);
  if (ret == STACK_NOMEM)
    return -ENOMEM;
  return count;
}

static ssize_t pop_show(struct kobject *kobj, struct kobj_attribute *attr,
                        char *buf) {
  int value, ret;

  ret = stack_pop(&value);
  if (ret == STACK_EMPTY)
    return sysfs_emit(buf, "stack is empty\n");
  return sysfs_emit(buf, "%d\n", value);
}

static ssize_t peek_show(struct kobject *kobj, struct kobj_attribute *attr,
                         char *buf) {
  int value, ret;

  ret = stack_peek(&value);
  if (ret == STACK_EMPTY)
    return sysfs_emit(buf, "stack is empty\n");
  return sysfs_emit(buf, "%d\n", value);
}

static ssize_t size_show(struct kobject *kobj, struct kobj_attribute *attr,
                         char *buf) {
  return sysfs_emit(buf, "%d\n", stack_size());
}

static ssize_t is_empty_show(struct kobject *kobj, struct kobj_attribute *attr,
                             char *buf) {
  return sysfs_emit(buf, "%d\n", stack_is_empty());
}

static ssize_t clear_store(struct kobject *kobj, struct kobj_attribute *attr,
                           const char *buf, size_t count) {
  stack_clear();
  return count;
}

static struct kobj_attribute push_attr = __ATTR_WO(push);
static struct kobj_attribute pop_attr = __ATTR_RO(pop);
static struct kobj_attribute peek_attr = __ATTR_RO(peek);
static struct kobj_attribute size_attr = __ATTR_RO(size);
static struct kobj_attribute is_empty_attr = __ATTR_RO(is_empty);
static struct kobj_attribute clear_attr = __ATTR_WO(clear);

static struct attribute *stack_attrs[] = {
    &push_attr.attr,
    &pop_attr.attr,
    &peek_attr.attr,
    &size_attr.attr,
    &is_empty_attr.attr,
    &clear_attr.attr,
    NULL,
};

static const struct attribute_group stack_attr_group = {
    .attrs = stack_attrs,
};

int kernel_stack_sysfs_init(void) {
  int ret;

  stack_kobj = kobject_create_and_add(KERNEL_STACK_NAME, kernel_kobj);
  if (!stack_kobj)
    return -ENOMEM;

  ret = sysfs_create_group(stack_kobj, &stack_attr_group);
  if (ret) {
    kobject_put(stack_kobj);
    stack_kobj = NULL;
    return ret;
  }

  return 0;
}

void kernel_stack_sysfs_exit(void) {
  if (stack_kobj) {
    sysfs_remove_group(stack_kobj, &stack_attr_group);
    kobject_put(stack_kobj);
    stack_kobj = NULL;
  }
}
