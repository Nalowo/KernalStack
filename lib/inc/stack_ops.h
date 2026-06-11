#ifndef STACK_OPS_H
#define STACK_OPS_H

int stack_push(int value);
int stack_pop(int *out);
int stack_peek(int *out);
int stack_is_empty(void);
int stack_size(void);

#endif /* STACK_OPS_H */
