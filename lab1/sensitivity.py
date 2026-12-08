"""Лабораторная 1, раздел 7: чувствительность и число обусловленности κ_lab.

Запуск: python3 sensitivity.py
Результат: сводка в терминале, полные таблицы в results/7_*.txt,
графики results/7_hist_N.png и results/7_share_changed.png
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from counting import count_iter

RESULTS = Path(__file__).parent / "results"
_cache = {}


def N(a, b, c):
    """N(a, b, c) с запоминанием: одну и ту же точку считаем один раз."""
    key = (a, b, c)
    if key not in _cache:
        _cache[key] = count_iter(a, b, c)
    return _cache[key]


def perturbations(a, b, c):
    """Допустимые возмущения «один параметр на ±1» из п. 7.1."""
    result = [
        ("a+1", ((a + 1) % b, b, c)),
        ("a-1", ((a - 1) % b, b, c)),
        ("c+1", (a, b, (c + 1) % b)),
        ("c-1", (a, b, (c - 1) % b)),
        ("b+1", (a % (b + 1), b + 1, c % (b + 1))),
    ]
    if b - 1 >= 2:
        result.append(("b-1", (a % (b - 1), b - 1, c % (b - 1))))
    return result


def input_change(p, q):
    changes = []
    for old, new in zip(p, q):
        changes.append(abs(new - old) / max(abs(old), 1))
    return max(changes)


def sensitivity(p, q):
    """Регуляризованная S(p, q - p) из п. 7.1.
    None — если знаменатель равен 0 (такое возмущение пропускается)."""
    n_p, n_q = N(*p), N(*q)
    out_change = abs(n_q - n_p) / max(n_p, 1)
    in_change = input_change(p, q)
    if in_change == 0:
        return None
    return out_change / in_change


def kappa(p):
    """κ_lab(p) = максимум S по всем допустимым возмущениям.
    Возвращает (κ, на каком возмущении достигается)."""
    best, best_name = 0.0, "-"
    for name, q in perturbations(*p):
        s = sensitivity(p, q)
        if s is not None and s > best:
            best, best_name = s, name
    return best, best_name


def fmt(p):
    return f"({p[0]}, {p[1]}, {p[2]})"


def tables_1_2():
    bs, as_ = [7, 11, 13, 17], [2, 3, 5]
    kinds = ["c+1", "a+1", "a-1", "b+1", "b-1"]
    stats = {k: [0, 0, 0, 0] for k in kinds}
    jumps_c = []
    with open(RESULTS / "7_tables_1_2.txt", "w", encoding="utf-8") as f:
        f.write("a  b  c | N(p) | N после: " + "  ".join(f"{k:>4}" for k in kinds) + "\n")
        for b in bs:
            for a in as_:
                for c in range(b):
                    p = (a, b, c)
                    pert = dict(perturbations(*p))
                    row = []
                    for k in kinds:
                        n_q = N(*pert[k])
                        d = abs(n_q - N(*p))
                        stats[k][0] += 1
                        stats[k][1] += d != 0
                        stats[k][2] += d
                        stats[k][3] = max(stats[k][3], d)
                        row.append(n_q)
                    if row[0] != N(*p):
                        jumps_c.append((p, N(*p), row[0]))
                    f.write(f"{a:<2} {b:<2} {c:<2} | {N(*p):>4} | "
                            + "         " + "  ".join(f"{n:>4}" for n in row) + "\n")

    print("=== 7.2.1: изменение c -> (c+1) mod b меняет N скачком (примеры) ===")
    jumps_c.sort(key=lambda t: -abs(t[2] - t[1]))
    print("   p          N(p)  N(a,b,c+1)")
    for p, n0, n1 in jumps_c[:6]:
        print(f"  {fmt(p):<11} {n0:>4} {n1:>6}")
    print(f"  всего таких точек: {len(jumps_c)} из {stats['c+1'][0]}")
    print()

    print("=== 7.2.2: какое возмущение опаснее (b в {7,11,13,17}, a в {2,3,5}, все c) ===")
    print(f"  {'возм.':<5} {'доля ΔN≠0':>10} {'средний |ΔN|':>13} {'max |ΔN|':>9}")
    for k in kinds:
        total, changed, s, mx = stats[k]
        print(f"  {k:<5} {changed / total:>10.2f} {s / total:>13.2f} {mx:>9}")
    print("  Полные таблицы: results/7_tables_1_2.txt")
    print()


def task_3():
    points = [(2, 7, 4), (2, 7, 3), (3, 11, 1), (0, 7, 0), (0, 7, 1),
              (2, 13, 1), (5, 17, 16), (3, 17, 9), (1, 11, 1), (10, 11, 1)]
    print("=== 7.2.3: κ_lab в 10 точках ===")
    print(f"  {'p':<12} {'N(p)':>4} {'κ_lab':>7}  где достигается")
    best = None
    for p in points:
        k, where = kappa(p)
        print(f"  {fmt(p):<12} {N(*p):>4} {k:>7.2f}  {where}")
        if best is None or k > best[1]:
            best = (p, k, where)
    print(f"  Наибольшая оценка: {fmt(best[0])}, κ_lab = {best[1]:.2f} ({best[2]})")
    print()


def task_4():
    print("=== 7.2.4: N(p) = 0, а после одного изменения N(p') > 0 ===")
    found = {}
    for b in [7, 11, 13, 17]:
        for a in [2, 3, 5]:
            for c in range(b):
                p = (a, b, c)
                if N(*p) != 0:
                    continue
                for name, q in perturbations(*p):
                    kind = name[0]
                    if N(*q) > 0 and kind not in found and p not in [row[0] for row in found.values()]:
                        found[kind] = (p, name, q)
    for kind in ["c", "a", "b"]:
        if kind not in found:
            continue
        p, name, q = found[kind]
        s = sensitivity(p, q)
        rel_in = input_change(p, q)
        print(f"  p = {fmt(p)}, {name}: p' = {fmt(q)}")
        print(f"    N(p) = {N(*p)}, N(p') = {N(*q)}")
        print("    При N = 0 отношение не определено. При знаменателе, стремящемся к нулю справа, предел равен +∞.")
        print(f"    регуляризованно: |ΔN|/max(N(p),1) = {abs(N(*q) - N(*p))}/1, "
              f"отн. изменение входа = {rel_in:.4f}  =>  S = {s:.2f}")
    print()


def task_5():
    hist = {}
    zero = ge2 = total = 0
    best = None
    stable_example = None
    share_any, share_a, share_b, share_c, b_values = [], [], [], [], []

    for b in range(2, 51):
        cnt = ch_any = ch_a = ch_b = ch_c = 0
        for a in range(b):
            for c in range(b):
                p = (a, b, c)
                n = N(*p)
                hist[n] = hist.get(n, 0) + 1
                total += 1
                zero += n == 0
                ge2 += n >= 2
                k, where = kappa(p)
                if best is None or k > best[1]:
                    best = (p, k, where)
                pert = perturbations(*p)
                changed = {name[0] for name, q in pert if N(*q) != n}
                cnt += 1
                ch_any += bool(changed)
                ch_a += "a" in changed
                ch_b += "b" in changed
                ch_c += "c" in changed
                if (not changed and len(pert) == 6 and n > 0
                        and (stable_example is None or b > stable_example[1])):
                    stable_example = p
        b_values.append(b)
        share_any.append(ch_any / cnt)
        share_a.append(ch_a / cnt)
        share_b.append(ch_b / cnt)
        share_c.append(ch_c / cnt)

    print("=== 7.2.5: мини-исследование, все (a, b, c) при 2 <= b <= 50 ===")
    print(f"  всего точек:      {total}")
    print(f"  точек с N = 0:    {zero} ({zero / total:.1%})")
    print(f"  точек с N >= 2:   {ge2} ({ge2 / total:.1%})")
    print(f"  max κ_lab:        {best[1]:.2f} в точке {fmt(best[0])}, "
          f"N = {N(*best[0])}, достигается на {best[2]}")
    q = dict(perturbations(*best[0]))[best[2]]
    print(f"                    там {fmt(best[0])} -> {fmt(q)}: N {N(*best[0])} -> {N(*q)}")
    if stable_example:
        p = stable_example
        print(f"  устойчивая точка (все 6 возмущений не меняют N, N > 0): {fmt(p)}, N = {N(*p)}")
        for name, q in perturbations(*p):
            print(f"    {name}: {fmt(q)} -> N = {N(*q)}")

    ns = sorted(hist)
    # Создаём отдельный рисунок, затем сохраняем его через savefig.
    plt.figure(figsize=(7, 4.5))
    plt.bar(ns, [hist[n] for n in ns])
    plt.yscale("log")
    plt.xlabel("N(a, b, c)")
    plt.ylabel("число точек (лог. шкала)")
    plt.title("Распределение N по всем (a, b, c), b ≤ 50")
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(RESULTS / "7_hist_N.png", dpi=150)

    # Создаём отдельный рисунок, затем сохраняем его через savefig.
    plt.figure(figsize=(7, 4.5))
    plt.plot(b_values, share_any, "k-", lw=2, label="хотя бы одно из 6 возмущений")
    plt.plot(b_values, share_c, label="возмущение c")
    plt.plot(b_values, share_a, label="возмущение a")
    plt.plot(b_values, share_b, label="возмущение b")
    plt.xlabel("b")
    plt.ylabel("доля точек с ΔN ≠ 0")
    plt.title("Доля точек, где возмущение меняет N")
    plt.ylim(0, 1.05)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS / "7_share_changed.png", dpi=150)
    print("  Графики: results/7_hist_N.png, results/7_share_changed.png")


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    tables_1_2()
    task_3()
    task_4()
    task_5()
