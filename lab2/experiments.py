"""Запуск: python3 experiments.py. Для графиков нужен matplotlib."""
from math import log10
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from methods import search

out = Path(__file__).parent / "results"
out.mkdir(exist_ok=True)
methods = ["Сетка", "Дихотомия", "Золотое", "Фибоначчи"]
c, r = 0.37, 0.4
functions = {
    "f1": (lambda x: x, -2, -2, -2),
    "f2": (lambda x: -x, 2, 2, -2),
    "f3": (lambda x: (x-c)**2, c, c, 0),
    "f4": (lambda x: abs(x-c), c, c, 0),
    "f5": (lambda x: (x-c)**4, c, c, 0),
    "f6": (lambda x: max(abs(x-c)-r, 0)**2, c-r, c+r, 0),
    "f0": (lambda x: 1, -2, 2, 1),
    "край": (lambda x: (x-2)**2, 2, 2, 0),
    "g": (lambda x: min((x-1.2)**2, (x+0.8)**2+0.15), 1.2, 1.2, 0)
}
rows = []


def run(name, method, eps=None, budget=None, a=-2, A=1, B=0, group="точность"):
    f, low, high, minimum = functions[name]
    result = search(lambda x: A*f(x)+B, method, a, 2, eps, budget)
    result.update(name=name, method=method, eps=eps, budget=budget,
                  start=a, A=A, B=B, group=group)
    rows.append(result)
    if "nodes" in result:
        return
    x = result["x"]
    result["Ex"] = max(low-x, x-high, 0)
    result["Ef"] = f(x)-minimum
    result["L"] = result["b"]-result["a"]
    if budget:
        assert result["nf"] <= budget
    if group != "масштаб" and name != "g":
        assert result["Ex"] <= result["L"]/2 + 1e-14


def save(name):
    for ax in plt.gcf().axes:
        ax.grid(alpha=0.3)
    # Подбираем отступы, чтобы подписи осей не пересекались.
    plt.tight_layout()
    plt.savefig(out / name, dpi=160)
    plt.close()


def plots():
    # subplots создаёт два графика рядом. По оси длины используем логарифмы.
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for row in rows:
        if row["name"] != "f3" or row["group"] != "точность":
            continue
        if row["eps"] != 1e-4 or row["method"] == "Сетка":
            continue
        lengths = [h[1]-h[0] for h in row["history"]] + [row["L"]]
        ratios = [v/u for u, v in zip(lengths, lengths[1:])]
        axes[0].semilogy(lengths, ".-", label=row["method"])
        axes[1].plot(ratios, ".-")
    axes[0].legend()
    axes[0].set(xlabel="Шаг k", ylabel="Длина Lₖ")
    axes[1].set(xlabel="Шаг k", ylabel="Отношение соседних длин")
    save("length.png")

    fig, axes = plt.subplots(2, 3, figsize=(11, 6))
    for ax, name in zip(axes.flat, list(functions)[:6]):
        for method, marker in zip(methods, "os^x"):
            data = [z for z in rows if z["group"] == "точность"
                    and z["name"] == name and z["method"] == method and "nf" in z]
            ax.semilogy([-log10(z["eps"]) for z in data],
                        [z["nf"] for z in data], marker+"-", label=method)
        ax.set(title=name, xlabel="−lg ε", ylabel="Nf", xticks=[2,4,6])
    axes[0,0].legend(fontsize=8)
    save("cost.png")

    fig, axes = plt.subplots(2, 3, figsize=(11, 6))
    for line, name in zip(axes, ["f3", "f6"]):
        for ax, key in zip(line, ["L", "Ex", "Ef"]):
            for method, marker in zip(methods, "os^x"):
                data = [z for z in rows if z["group"] == "бюджет"
                        and z["name"] == name and z["method"] == method]
                ax.plot([z["nf"] for z in data], [z[key] for z in data],
                        marker+"-", label=method)
            ax.set(xlabel="Nf", ylabel=name+" : "+key)
            ax.set_yscale("symlog", linthresh=1e-16 if key=="Ef" else 1e-8)
    axes[0,0].legend(fontsize=8)
    save("budget.png")

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, a in zip(axes, [-2, 0.5]):
        xs = [a+i*(2-a)/1000 for i in range(1001)]
        ax.plot(xs, [functions["g"][0](x) for x in xs])
        ax.plot(1.2, 0, "ro")
        ax.set(xlabel="x", ylabel="g(x)", title=f"[{a}, 2]")
    save("g.png")


if __name__ == "__main__":
    for name in list(functions)[:6]:
        for eps in [1e-2, 1e-4, 1e-6]:
            for method in methods:
                run(name, method, eps)
    for method in methods:
        for name in ["f0", "край"]:
            run(name, method, 1e-4, group="проверка")
        for a in [-2, 0.5]:
            run("g", method, 1e-4, a=a, group="два минимума")
    for name in ["f3", "f6"]:
        for n in [10, 20, 40]:
            for method in methods:
                run(name, method, budget=n, group="бюджет")
    for name in ["f3", "f5"]:
        for A in [1e-12, 1, 1e12]:
            for B in [0, 1e16]:
                run(name, "Золотое", 1e-6, A=A, B=B, group="масштаб")
    for name in ["f3", "f4", "f5"]:
        for eps in [1e-4, 1e-6]:
            run(name, "Брент", eps, group="Брент")
    with open(out / "runs.json", "w", encoding="utf-8") as file:
        json.dump(rows, file, ensure_ascii=False)
    for z in rows:
        print(z["name"], z["method"], z["eps"] or z["budget"],
              z.get("nf"), z.get("x"), z.get("Ex"), z["reason"])
    plots()
