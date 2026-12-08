from math import ceil, sqrt

tau = (sqrt(5) - 1) / 2


def finish(a, b, value, values, history, reason):
    x = (a + b) / 2
    y = value(x)
    return dict(x=x, y=y, a=a, b=b, steps=len(history),
                nf=len(values), reason=reason, history=history)


def search(f, method, a=-2, b=2, eps=None, budget=None):
    """Задаётся либо точность, либо общий бюджет обращений."""
    if (eps is None) == (budget is None):
        raise ValueError("Укажи один критерий остановки")
    if budget is not None and budget < 5:
        raise ValueError("Нужно хотя бы 5 обращений")
    if a >= b or (eps is not None and eps <= 0):
        raise ValueError("Проверь границы и точность")

    methods = {"Сетка": grid, "Дихотомия": dichotomy, "Золотое": golden,
               "Фибоначчи": fibonacci, "Брент": brent}
    if method not in methods:
        raise ValueError("Неизвестный метод")
    if method == "Брент" and eps is None:
        raise ValueError("Для Брента нужна точность")

    values = {}

    # Повторный запрос в той же точке не увеличивает Nf.
    def value(x):
        if x not in values:
            values[x] = f(x)
        return values[x]

    value(a)
    value(b)
    if eps and b - a <= 2 * eps:
        return finish(a, b, value, values, [], "точность")
    return methods[method](a, b, eps, budget, value, values)


def grid(a, b, eps, budget, value, values):
    history = []
    n = ceil((b - a) / eps) + 1 if eps else budget - 1
    if n > 100000:
        return dict(nodes=n, reason="превышен лимит", history=[])
    nodes = [a + (b - a) * i / (n - 1) for i in range(n)]
    nodes[-1] = b
    # При округлении длина двух соседних участков может превысить 2ε.
    if eps and max(nodes[j+2] - nodes[j] for j in range(n-2)) > 2*eps:
        n += 1
        if n > 100000:
            return dict(nodes=n, reason="превышен лимит", history=[])
        nodes = [a + (b - a) * i / (n - 1) for i in range(n)]
        nodes[-1] = b
    i = min(range(n), key=lambda j: value(nodes[j]))
    history.append((a, b, nodes, i))
    a, b = nodes[max(i - 1, 0)], nodes[min(i + 1, n - 1)]
    reason = "бюджет"
    if eps:
        reason = "точность" if b - a <= 2 * eps else "округление"
    return finish(a, b, value, values, history, reason)


def dichotomy(a, b, eps, budget, value, values):
    history = []
    delta = eps / 2 if eps else 1e-8
    while True:
        if eps and b - a <= 2 * eps:
            return finish(a, b, value, values, history, "точность")
        mid = (a + b) / 2
        c, d = mid - delta, mid + delta
        if not a < c < d < b:
            return finish(a, b, value, values, history, "округление")
        new = (c not in values) + (d not in values)
        if budget and len(values) + new > budget - 1:
            return finish(a, b, value, values, history, "бюджет")
        left = value(c) <= value(d)
        history.append((a, b, c, d, left))
        if left:
            b = d
        else:
            a = c


def golden(a, b, eps, budget, value, values):
    history = []
    c, d = b - tau * (b - a), a + tau * (b - a)
    while True:
        if eps and b - a <= 2 * eps:
            return finish(a, b, value, values, history, "точность")
        if not a < c < d < b:
            return finish(a, b, value, values, history, "округление")
        new = (c not in values) + (d not in values)
        if budget and len(values) + new > budget - 1:
            return finish(a, b, value, values, history, "бюджет")
        left = value(c) <= value(d)
        history.append((a, b, c, d, left))
        if left:
            b = d
        else:
            a = c
        # Одна из старых точек подходит для следующего шага.
        if left:
            d = c
            c = b - tau * (b - a)
        else:
            c = d
            d = a + tau * (b - a)


def fibonacci(a, b, eps, budget, value, values):
    history = []
    fib = [0, 1, 1, 2]
    if eps:
        while (b - a) / fib[-1] > 1.99 * eps:
            fib.append(fib[-1] + fib[-2])
    else:
        while len(fib) - 1 < budget - 2:
            fib.append(fib[-1] + fib[-2])
    m = len(fib) - 1
    c = a + (b - a) * fib[m-2] / fib[m]
    d = a + (b - a) * fib[m-1] / fib[m]
    while True:
        if eps and b - a <= 2 * eps:
            return finish(a, b, value, values, history, "точность")
        # При m = 3 точки совпали бы, поэтому вторую немного сдвигаем.
        if m == 3:
            d = c + 0.001 * (b - a)
        if not a < c < d < b:
            return finish(a, b, value, values, history, "округление")
        new = (c not in values) + (d not in values)
        if budget and len(values) + new > budget - 1:
            return finish(a, b, value, values, history, "бюджет")
        left = value(c) <= value(d)
        history.append((a, b, c, d, left))
        if left:
            b = d
        else:
            a = c
        m -= 1
        if m == 2:
            if budget:
                return finish(a, b, value, values, history, "бюджет")
            return finish(a, b, value, values, history, "точность" if b-a <= 2*eps else "округление")
        ratio = fib[m-1] / fib[m]
        if left:
            d = c
            c = b - ratio * (b - a)
        else:
            c = d
            d = a + ratio * (b - a)
        if m == 3 and left:
            c = d


def brent(a, b, eps, budget, value, values):
    history = []
    x = w = v = a + (1 - tau) * (b - a)
    fx = fw = fv = value(x)
    previous = 0
    while b - a > 2 * eps:
        mid = (a + b) / 2
        gap = eps / 4
        kind = "золотой"
        step = (1 - tau) * ((b if x < mid else a) - x)
        # Заменяем золотой шаг вершиной параболы, если она подходит.
        if len({x, w, v}) == 3:
            s = (fw - fx) / (w - x)
            t = (fv - fx) / (v - x)
            q = (t - s) / (v - w)
            if q > 0:
                u = (x + w - s / q) / 2
                if a + gap < u < b - gap and abs(u - x) < abs(previous) / 2:
                    step = u - x
                    kind = "парабола"
        if abs(step) < gap:
            step = gap if x < mid else -gap
            kind = "малый шаг"
        u = x + step
        if u == x or not a < u < b:
            return finish(a, b, value, values, history, "округление")
        history.append((a, b, x, u, kind))
        previous = step
        fu = value(u)
        if fu < fx or (fu == fx and u < x):
            if u < x:
                b = x
            else:
                a = x
            v, w, x = w, x, u
            fv, fw, fx = fw, fx, fu
        else:
            if u < x:
                a = u
            else:
                b = u
            if fu <= fw or w == x:
                v, w = w, u
                fv, fw = fw, fu
            elif fu <= fv or v == x or v == w:
                v, fv = u, fu
    return finish(a, b, value, values, history, "точность")
