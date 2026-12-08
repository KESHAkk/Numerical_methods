"""Лабораторная 1, разделы 3-4: число решений a^y ≡ c (mod b).

Соглашения (раздел 3 задания):
  * b >= 2;  a, c из {0, ..., b-1};
  * y пробегает {0, ..., b-1};
  * 0^0 = 1.
Все три функции обязаны возвращать одно и то же N(a, b, c).
"""


def count_naive(a: int, b: int, c: int) -> int:
    """Для каждого y отдельно: a^y mod b через y умножений. O(b^2)."""
    count = 0
    for y in range(b):
        r = 1
        for _ in range(y):
            r = r * a % b
        if r == c:
            count += 1
    return count


def power_mod(a, y, b):
    """a^y mod b двоичным (быстрым) возведением в степень. O(log y) умножений.

    Инвариант цикла: result * base^e ≡ a^y (mod b).
    """
    result = 1
    base = a % b
    e = y
    while e > 0:
        if e % 2 == 1:
            result = result * base % b
        base = base * base % b
        e = e // 2
    return result


def count_fastpow(a: int, b: int, c: int) -> int:
    """Для каждого y — power_mod. O(b log b)."""
    count = 0
    for y in range(b):
        if power_mod(a, y, b) == c:
            count += 1
    return count


def count_iter(a: int, b: int, c: int) -> int:
    """Один проход по y: r_{y+1} = r_y * a mod b. O(b)."""
    count = 0
    r = 1
    for y in range(b):
        if r == c:
            count += 1
        r = r * a % b
    return count


def check_power_mod():
    """Сверяем свою power_mod со встроенной pow на всех малых входах."""
    for b in range(2, 40):
        for a in range(b):
            for y in range(60):
                assert power_mod(a, y, b) == pow(a, y, b), (a, y, b)
    print("power_mod совпадает с pow на всех a, y при b < 40")


def check_all(max_b=30):
    """Три функции должны совпадать на ВСЕХ (a, b, c) с b <= max_b."""
    bad = 0
    for b in range(2, max_b + 1):
        for a in range(b):
            for c in range(b):
                n = count_naive(a, b, c)
                if count_fastpow(a, b, c) != n or count_iter(a, b, c) != n:
                    print("Расхождение:", a, b, c)
                    bad += 1
    print(f"Все (a, b, c) при b <= {max_b} проверены, расхождений: {bad}")


if __name__ == "__main__":
    table = [
        (2, 7, 4, 2),
        (2, 7, 3, 0),
        (3, 11, 1, 3),
        (0, 7, 0, 6),
        (0, 7, 1, 1),
    ]
    print(f"{'a':>3} {'b':>3} {'c':>3} | {'N':>3} | {'naive':>5} {'fast':>5} {'iter':>5} |")
    for a, b, c, expected in table:
        n1 = count_naive(a, b, c)
        n2 = count_fastpow(a, b, c)
        n3 = count_iter(a, b, c)
        ok = "ok" if n1 == n2 == n3 == expected else "ОШИБКА"
        print(f"{a:>3} {b:>3} {c:>3} | {expected:>3} | {n1:>5} {n2:>5} {n3:>5} | {ok}")
    print()
    check_power_mod()
    check_all()
