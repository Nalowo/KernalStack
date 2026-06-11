#ifndef KERNEL_STACK_H
#define KERNEL_STACK_H

#define KERNEL_STACK_NAME "kernel_stack"

#define STACK_OK 0       /* Операция успешна       */
#define STACK_EMPTY -1   /* Стек пуст              */
#define STACK_NOMEM -2   /* Нет памяти             */
#define STACK_INVALID -3 /* Неверный параметр      */

int kernel_stack_sysfs_init(void);
void kernel_stack_sysfs_exit(void);

#endif /* KERNEL_STACK_H */
