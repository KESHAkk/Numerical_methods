"""Лабораторная 1, раздел 8: разреженная модель (k = 500 точек y на всём диапазоне).

Запуск: python3 sparse.py   (идёт несколько минут: есть замеры по 10-60 с)
"""

from counting import power_mod
from sensitivity import input_change, perturbations
from full_range import measure, mults_power_mod

K = 500
LIMIT = 60.0


def sparse_ys(b, k=K):
    """Y(b) = { floor(i(b-1)/(k-1)) : i = 0..k-1 }.
    Это МНОЖЕСТВО: при b < k разные i дают одинаковые y, повторы отбрасываем."""
    return {i * (b - 1) // (k - 1) for i in range(k)}


def count_sp_naive(a: int, b: int, c: int) -> int:
    """Для каждого y из Y(b) — наивное возведение (y умножений). O(k·b)."""
    count = 0
    for y in sparse_ys(b):
        r = 1
        for _ in range(y):
            r = r * a % b
        if r == c:
            count += 1
    return count


def count_sp_fastpow(a: int, b: int, c: int) -> int:
    """Для каждого y из Y(b) — быстрое возведение. O(k·log b)."""
    count = 0
    for y in sparse_ys(b):
        if power_mod(a, y, b) == c:
            count += 1
    return count


def count_sp_iter(a: int, b: int, c: int) -> int:
    """Скан всего диапазона y = 0..b-1 с пересчётом r = a^y, учитываем только y из Y(b).
    O(b): перескочить к следующему y из Y нельзя — для этого нужно a^шаг."""
    ys = sparse_ys(b)
    count = 0
    r = 1
    for y in range(b):
        if r == c and y in ys:
            count += 1
        r = r * a % b
    return count


def check_equal():
    print("=== 8.3.1: совпадение трёх реализаций ===")
    bad = checked = 0
    for b in range(2, 61):
        for a in range(b):
            for c in range(b):
                n = count_sp_fastpow(a, b, c)
                if count_sp_naive(a, b, c) != n or count_sp_iter(a, b, c) != n:
                    bad += 1
                checked += 1
    cases = [(b, a, c) for b in [100, 499, 500, 501, 1000, 4999, 10_000]
             for a in [2, 3, 7] for c in [1, 4]]
    cases += [(100_000, 2, 1), (100_000, 3, 1), (100_000, 99_999, 1)]
    for b, a, c in cases:
        n = count_sp_fastpow(a, b, c)
        if count_sp_naive(a, b, c) != n or count_sp_iter(a, b, c) != n:
            print("  Расхождение:", a, b, c)
            bad += 1
        checked += 1
    print(f"  проверено наборов (a, b, c): {checked}, расхождений: {bad}")
    print(f"  пример: N_sp(99999, 10^5, 1) = {count_sp_fastpow(99_999, 100_000, 1)}")

    b = 100
    ys_list = [i * (b - 1) // (K - 1) for i in range(K)]
    print(f"  ловушка: при b = {b} индексов i = {len(ys_list)}, различных y = {len(set(ys_list))}")
    print()


def mult_table():
    print("=== Раздел 5: число модульных умножений, разреженный режим (k = 500) ===")
    print(f"{'b':>9} | {'naive':>12} {'fastpow':>9} {'iter':>8} | {'k·log2 b':>9}")
    for e in [3, 5, 7, 9, 12, 15]:
        b = 10 ** e
        ys = sparse_ys(b)
        naive = sum(ys)
        fast = sum(mults_power_mod(y) for y in ys)
        print(f"  10^{e:<4} | {naive:>12.2e} {fast:>9} {'10^' + str(e):>8} | {K * b.bit_length():>9}")
    print()


def human(t):
    """Секунды в понятные единицы."""
    for unit, size in [("лет", 365 * 86400), ("сут", 86400), ("ч", 3600), ("мин", 60)]:
        if t >= size:
            return f"{t / size:.3g} {unit}"
    return f"{t:.3g} с"


def timing_table():
    print("=== 8.3.2: время, с (a = 2, c = 1, k = 500); > 60 с — не выполнять ===")
    funcs = [("count_sp_naive", count_sp_naive),
             ("count_sp_fastpow", count_sp_fastpow),
             ("count_sp_iter", count_sp_iter)]
    last = {}
    print(f"{'b':>7} | " + " | ".join(f"{name:>26}" for name, _ in funcs))
    for e in [3, 5, 7, 9, 12, 15]:
        b = 10 ** e
        cells = []
        for name, f in funcs:
            if name == "count_sp_fastpow" or name not in last:
                estimate = 0.0
            else:
                b0, t0 = last[name]
                estimate = t0 * b / b0
            if estimate > LIMIT:
                cells.append(f"не выполнять (~{human(estimate)})")
            else:
                t = measure(f, 2, b, 1)
                last[name] = (b, t)
                cells.append(f"{t:.4f}")
        print(f"  10^{e:<3} | " + " | ".join(f"{s:>26}" for s in cells))
    print("  Оценка = последний замер × (b / b_замера): naive O(k·b), iter O(b).")
    print()


def n_sp(p):
    return count_sp_fastpow(*p)


def kappa_sp(p):
    a, b, c = p
    pert = perturbations(a, b, c)
    n0 = n_sp(p)
    rows = []
    for name, q in pert:
        nq = n_sp(q)
        rel_in = input_change(p, q)
        s = (abs(nq - n0) / max(n0, 1)) / rel_in
        rows.append((name, q, nq, s))
    return rows


def kappa_big_b():
    print("=== 8.3.3: κ_lab разреженной модели при больших b ===")
    for a, c in [(3, 1), (2, 1)]:
        for e in [6, 9, 12]:
            b = 10 ** e
            p = (a, b, c)
            rows = kappa_sp(p)
            k = max(r[3] for r in rows)
            where = [r[0] for r in rows if r[3] == k]
            detail = ", ".join(f"{name}: N={nq}" for name, _, nq, _ in rows)
            print(f"  a={a}, c={c}, b=10^{e}: N_sp = {n_sp(p)}, κ_lab = {k:.2f} ({'/'.join(where)})")
            print(f"      {detail}")
    print()


def task_8_3_4():
    print("=== 8.3.4: b = 10^12, c = 1 ===")
    b = 10 ** 12
    ys = sorted(sparse_ys(b))
    print(f"  y = 0 входит в Y(b); следующий y = {ys[1]}")
    for a in [0, 2, 3, 7, 10, 12345, 999_983, 1, b - 1]:
        print(f"  a = {a:<13} N_sp = {count_sp_fastpow(a, b, 1)}")
    print()


if __name__ == "__main__":
    check_equal()
    mult_table()
    kappa_big_b()
    task_8_3_4()
    timing_table()
