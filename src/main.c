#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/module.h>

#include "kernel_stack.h"
#include "stack.h"

static int __init kernel_stack_init(void) {
  int ret;

  stack_init();

  ret = kernel_stack_sysfs_init();
  if (ret) {
    pr_err("%s: ошибка регистрации sysfs: %d\n", KERNEL_STACK_NAME, ret);
    return ret;
  }

  pr_info("%s: модуль загружен\n", KERNEL_STACK_NAME);
  return 0;
}

static void __exit kernel_stack_exit(void) {
  kernel_stack_sysfs_exit();
  stack_clear();

  pr_info("%s: модуль выгружен\n", KERNEL_STACK_NAME);
}

module_init(kernel_stack_init);
module_exit(kernel_stack_exit);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("Vlad");
MODULE_DESCRIPTION("Стек на связных списках ядра с управлением через sysfs");
MODULE_VERSION("1.0");
