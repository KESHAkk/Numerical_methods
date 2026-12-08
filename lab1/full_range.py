"""Лабораторная 1, разделы 5 и 6.2: сложность и замеры времени на полном диапазоне.

Запуск: python3 full_range.py
Результат: таблицы в терминале и график results/full_range_time.png
"""

import math
from pathlib import Path
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from counting import count_naive, count_fastpow, count_iter

RESULTS = Path(__file__).parent / "results"


def mults_power_mod(y):
    """Сколько модульных умножений делает power_mod(a, y, b).

    Каждая итерация цикла: одно возведение base в квадрат,
    плюс одно умножение result * base, если текущий бит равен 1.
    Итераций столько, сколько у y двоичных цифр.
    """
    count = 0
    e = y
    while e > 0:
        if e % 2 == 1:
            count += 1
        count += 1
        e = e // 2
    return count


def mults_full(b):
    """Число умножений трёх реализаций на полном диапазоне y = 0..b-1."""
    naive = sum(range(b))
    fast = sum(mults_power_mod(y) for y in range(b))
    it = b
    return naive, fast, it


def measure(func, a, b, c):
    """Время одного вызова, с. Быстрые вызовы повторяем и берём минимум,
    чтобы случайные задержки системы меньше влияли на результат."""
    best = math.inf
    total = 0.0
    runs = 0
    while runs < 5 and (runs == 0 or total < 0.5):
        t0 = time.perf_counter()
        func(a, b, c)
        t = time.perf_counter() - t0
        best = min(best, t)
        total += t
        runs += 1
    return best


def count_fastpow_builtin(a, b, c):
    """То же, что count_fastpow, но со встроенной pow (она написана на C)."""
    count = 0
    for y in range(b):
        if pow(a, y, b) == c:
            count += 1
    return count


def slope(xs, ys):
    """Наклон прямой, проведённой методом наименьших квадратов
    через точки (log10 x, log10 y)."""
    lx = [math.log10(x) for x in xs]
    ly = [math.log10(y) for y in ys]
    mx = sum(lx) / len(lx)
    my = sum(ly) / len(ly)
    num = sum((u - mx) * (v - my) for u, v in zip(lx, ly))
    den = sum((u - mx) ** 2 for u in lx)
    return num / den


def main():
    RESULTS.mkdir(exist_ok=True)

    print("=== Раздел 5: число модульных умножений, полный диапазон ===")
    print(f"{'b':>7} | {'naive':>12} {'fastpow':>10} {'iter':>7} | {'naive/iter':>10}")
    for b in [7, 100, 300, 1000, 3000, 10_000]:
        n, f, i = mults_full(b)
        print(f"{b:>7} | {n:>12} {f:>10} {i:>7} | {n / i:>10.1f}")
    print()

    a, c = 2, 1
    bs = [100, 300, 1000, 3000, 10_000]
    funcs = [
        ("count_naive", count_naive),
        ("count_fastpow", count_fastpow),
        ("count_iter", count_iter),
        ("fastpow со встроенной pow", count_fastpow_builtin),
    ]
    times = {name: [] for name, _ in funcs}

    print(f"=== 6.2: время, с (a = {a}, c = {c}) ===")
    print(f"{'b':>6} | " + " ".join(f"{name[:13]:>14}" for name, _ in funcs))
    for b in bs:
        row = []
        for name, f in funcs:
            t = measure(f, a, b, c)
            times[name].append(t)
            row.append(t)
        print(f"{b:>6} | " + " ".join(f"{t:>14.6f}" for t in row))
    print()

    print("Наклоны прямых в осях (log b, log t):")
    for name, _ in funcs:
        print(f"  {name:<28} {slope(bs, times[name]):.2f}")
    print()

    t_naive = times["count_naive"][-1]
    t_iter = times["count_iter"][-1]
    t_fast = times["count_fastpow"][-1]
    t_builtin = times["fastpow со встроенной pow"][-1]
    print(f"b = 10^4: naive медленнее iter в {t_naive / t_iter:.0f} раз")
    print(f"b = 10^4: своя power_mod медленнее встроенной pow в {t_fast / t_builtin:.1f} раз")
    print(f"Экстраполяция naive на b = 10^5: {t_naive:.2f} с * (10^5/10^4)^2 "
          f"= {t_naive * 100:.0f} с (~{t_naive * 100 / 60:.0f} мин) — замер не проводим")

    # loglog задаёт логарифмический масштаб по обеим осям.
    plt.figure(figsize=(7, 5))
    for name, _ in funcs:
        plt.loglog(bs, times[name], "o-", label=f"{name} (наклон {slope(bs, times[name]):.2f})")
    plt.xlabel("b")
    plt.ylabel("время, с")
    plt.title("Полный диапазон y = 0..b-1, a = 2, c = 1")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS / "full_range_time.png", dpi=150)
    print(f"График сохранён: {RESULTS}/full_range_time.png")


if __name__ == "__main__":
    main()
