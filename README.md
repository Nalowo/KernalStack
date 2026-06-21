# KernelStack

> Модуль ядра Linux: стек (LIFO) на связных списках ядра с управлением через sysfs.

Загружаемый модуль ядра, реализующий стек поверх списочного API ядра. В отличие от модулей на `module_param_cb`, управление здесь вынесено в отдельный sysfs-каталог `/sys/kernel/kernel_stack/` с обработчиками `*_show` / `*_store` — более «настоящий» интерфейс ядра. Код разделён на модули: экземпляр стека, операции и слой sysfs.

## Что демонстрирует

- **Списки ядра:** организация LIFO на связных списках ядра.
- **sysfs через kobject:** собственный каталог `/sys/kernel/kernel_stack/`, обработчики `*_show` / `*_store`, регистрация и снятие при выгрузке.
- **Модульная структура:** разделение на экземпляр стека (`stack.c`), операции (`stack_ops.c`) и интерфейс (`sysfs.c`).
- **Жизненный цикл модуля:** `module_init` / `module_exit`, инициализация и полная очистка стека при выгрузке, коды возврата.

## Структура

    KernalStack/
    ├── Makefile             # запуск сборки (прокси в дерево ядра)
    ├── Kbuild               # состав модуля (список объектников, флаги)
    ├── build/               # файлы сборки, файл модуля
    ├── inc/
    │   └── kernel_stack.h   # имя, коды возврата, объявления sysfs
    ├── src/
    │   ├── main.c           # module_init / module_exit
    │   └── sysfs.c          # /sys/kernel/kernel_stack/, обработчики *_show/*_store
    └── lib/
        ├── stack.c          # экземпляр стека, stack_init/stack_clear
        ├── stack_ops.c      # push/pop/peek/size/is_empty
        └── inc/
            ├── stack.h
            └── stack_ops.h

## Цели make
    make                 # сборка в -> build/kernel_stack.ko
    make clean           # очистка файлов сборки
    make load            # загрузка модуля в ядро
    make unload          # выгрузка модуля из ядра
    make check           # запуск скрипта тестирования модуля
    make format          # запуск форматирования иходного кода

## Проверка

    sudo insmod kernel_stack.ko
    echo 10 > /sys/kernel/kernel_stack/push
    echo 20 > /sys/kernel/kernel_stack/push
    cat /sys/kernel/kernel_stack/size      # 2
    cat /sys/kernel/kernel_stack/peek      # 20
    cat /sys/kernel/kernel_stack/pop       # 20
    cat /sys/kernel/kernel_stack/is_empty  # 0
    echo 1 > /sys/kernel/kernel_stack/clear
    sudo rmmod kernel_stack
    dmesg | tail                           # сообщения загрузки/выгрузки
