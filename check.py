#!/usr/bin/env python3
"""
test_kernel_stack.py — тест модуля kernel_stack.ko через sysfs.

Проверяет интерфейс /sys/kernel/kernel_stack/: push, pop, peek, size,
is_empty, clear; LIFO-порядок; граничные случаи (пустой стек); нагрузку.

Запуск (нужен root — пишем в sysfs):
    sudo ./test_kernel_stack.py                 # модуль уже загружен
    sudo ./test_kernel_stack.py --ko ./kernel_stack.ko   # сам insmod/rmmod
    sudo ./test_kernel_stack.py --ko ./kernel_stack.ko --keep  # не выгружать

Код возврата: 0 — все тесты прошли, 1 — есть провалы.
"""

import argparse
import os
import subprocess
import sys

SYSFS = "/sys/kernel/kernel_stack"

class C:
    G = "\033[32m"; R = "\033[31m"; Y = "\033[33m"; B = "\033[34m"; X = "\033[0m"

def _c(color, s):
    return s if not sys.stdout.isatty() else f"{color}{s}{C.X}"

def attr(name):
    return os.path.join(SYSFS, name)

def read(name):
    """Прочитать атрибут (одно открытие = один вызов *_show в ядре)."""
    with open(attr(name), "r") as f:
        return f.read().strip()

def write(name, value):
    """Записать в атрибут (echo). Возбуждает OSError при отказе ядра."""
    with open(attr(name), "w") as f:
        f.write(str(value))

def read_int_or_err(name):
    """
    Прочитать pop/peek. Возврат:
      (значение, None)  — если в стеке было число,
      (None, текст)     — если стек пуст / ошибка (нечисловой вывод).
    """
    raw = read(name)
    try:
        return int(raw), None
    except ValueError:
        return None, raw

class Runner:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def check(self, name, cond, detail=""):
        if cond:
            self.passed += 1
            print(f"  {_c(C.G, 'PASS')}  {name}")
        else:
            self.failed += 1
            print(f"  {_c(C.R, 'FAIL')}  {name}" + (f"  ({detail})" if detail else ""))

    def section(self, title):
        print(_c(C.B, f"\n[{title}]"))

    def summary(self):
        total = self.passed + self.failed
        print(_c(C.B, "\n" + "=" * 48))
        status = _c(C.G, "ALL PASSED") if self.failed == 0 else _c(C.R, "FAILURES")
        print(f"  {status}: {self.passed}/{total} прошли, {self.failed} провалов")
        return self.failed == 0

def reset(r):
    """Привести стек к пустому состоянию через clear."""
    write("clear", 1)

def test_initial_empty(r):
    r.section("Начальное состояние (после clear)")
    reset(r)
    r.check("size == 0", read("size") == "0", f"got {read('size')!r}")
    r.check("is_empty == 1", read("is_empty") == "1", f"got {read('is_empty')!r}")
    val, err = read_int_or_err("pop")
    r.check("pop на пустом → ошибка/сообщение, не число",
            val is None, f"got value {val!r}")
    val, err = read_int_or_err("peek")
    r.check("peek на пустом → ошибка/сообщение, не число",
            val is None, f"got value {val!r}")

def test_push_size_peek(r):
    r.section("push / size / peek")
    reset(r)
    for v in (10, 20, 30):
        write("push", v)
    r.check("size == 3 после трёх push", read("size") == "3", f"got {read('size')!r}")
    r.check("is_empty == 0", read("is_empty") == "0", f"got {read('is_empty')!r}")

    val, err = read_int_or_err("peek")
    r.check("peek возвращает вершину (30)", val == 30, f"got {val!r} / {err!r}")
    r.check("peek не меняет size (== 3)", read("size") == "3", f"got {read('size')!r}")

def test_lifo_order(r):
    r.section("LIFO-порядок (pop отдаёт в обратном порядке)")
    reset(r)
    pushed = [1, 2, 3, 4, 5]
    for v in pushed:
        write("push", v)

    popped = []
    for _ in range(len(pushed)):
        val, err = read_int_or_err("pop")
        if val is None:
            r.check("pop вернул число", False, f"err {err!r}")
            return
        popped.append(val)

    r.check("порядок pop == обратный push",
            popped == list(reversed(pushed)),
            f"pushed {pushed}, popped {popped}")
    r.check("после извлечения всех size == 0", read("size") == "0", f"got {read('size')!r}")
    r.check("после извлечения всех is_empty == 1",
            read("is_empty") == "1", f"got {read('is_empty')!r}")

def test_pop_decrements(r):
    r.section("pop уменьшает размер по одному")
    reset(r)
    for v in (7, 8, 9):
        write("push", v)
    read_int_or_err("pop")
    r.check("size == 2 после одного pop", read("size") == "2", f"got {read('size')!r}")
    read_int_or_err("pop")
    r.check("size == 1 после двух pop", read("size") == "1", f"got {read('size')!r}")

def test_clear(r):
    r.section("clear очищает стек")
    reset(r)
    for v in range(100, 110):
        write("push", v)
    r.check("size == 10 перед clear", read("size") == "10", f"got {read('size')!r}")
    write("clear", 1)
    r.check("size == 0 после clear", read("size") == "0", f"got {read('size')!r}")
    r.check("is_empty == 1 после clear", read("is_empty") == "1", f"got {read('is_empty')!r}")

def test_negative_values(r):
    r.section("Отрицательные значения")
    reset(r)
    write("push", -42)
    val, err = read_int_or_err("peek")
    r.check("peek возвращает -42", val == -42, f"got {val!r} / {err!r}")
    val, err = read_int_or_err("pop")
    r.check("pop возвращает -42", val == -42, f"got {val!r} / {err!r}")

def test_stress(r, n=1000):
    r.section(f"Нагрузка: push/pop {n} элементов")
    reset(r)
    for v in range(n):
        write("push", v)
    r.check(f"size == {n} после {n} push", read("size") == str(n), f"got {read('size')!r}")

    ok = True
    for expected in range(n - 1, -1, -1):
        val, err = read_int_or_err("pop")
        if val != expected:
            ok = False
            r.check("целостность LIFO под нагрузкой", False,
                    f"ожидал {expected}, получил {val!r}")
            break
    if ok:
        r.check("целостность LIFO под нагрузкой", True)
    r.check("size == 0 в конце", read("size") == "0", f"got {read('size')!r}")

def insmod(ko):
    print(_c(C.Y, f"insmod {ko}"))
    subprocess.run(["insmod", ko], check=True)

def rmmod(name="kernel_stack"):
    print(_c(C.Y, f"rmmod {name}"))
    subprocess.run(["rmmod", name], check=True)

def dmesg_tail(n=15):
    try:
        out = subprocess.run(["dmesg"], capture_output=True, text=True, check=True).stdout
        print(_c(C.B, "\n--- dmesg (хвост) ---"))
        print("\n".join(out.strip().splitlines()[-n:]))
    except Exception:
        pass

def main():
    ap = argparse.ArgumentParser(description="Тест модуля kernel_stack.ko")
    ap.add_argument("--ko", help="путь к kernel_stack.ko: сделать insmod перед тестами")
    ap.add_argument("--keep", action="store_true", help="не выгружать модуль после тестов")
    ap.add_argument("--dmesg", action="store_true", help="показать хвост dmesg в конце")
    ap.add_argument("--stress", type=int, default=1000, help="число элементов в нагрузочном тесте")
    args = ap.parse_args()

    if os.geteuid() != 0:
        print(_c(C.R, "Нужны права root (запись в sysfs). Запусти через sudo."))
        return 2

    loaded_here = False
    if args.ko:
        if not os.path.exists(args.ko):
            print(_c(C.R, f"Файл не найден: {args.ko}"))
            return 2
        try:
            insmod(args.ko)
            loaded_here = True
        except subprocess.CalledProcessError as e:
            print(_c(C.R, f"insmod не удался: {e}"))
            return 2

    if not os.path.isdir(SYSFS):
        print(_c(C.R, f"Нет {SYSFS} — модуль не загружен? "
                      f"Загрузи его или передай --ko."))
        if loaded_here:
            rmmod()
        return 2

    r = Runner()
    try:
        test_initial_empty(r)
        test_push_size_peek(r)
        test_lifo_order(r)
        test_pop_decrements(r)
        test_clear(r)
        test_negative_values(r)
        test_stress(r, args.stress)
        reset(r)
    finally:
        if args.dmesg:
            dmesg_tail()
        if loaded_here and not args.keep:
            try:
                rmmod()
            except subprocess.CalledProcessError as e:
                print(_c(C.R, f"rmmod не удался: {e}"))

    ok = r.summary()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())