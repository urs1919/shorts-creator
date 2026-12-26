"""Red blood cell: true biconcave disc (Evans & Fung profile), diameter 1, lies flat in XY, origin at the center.
One mesh after `k.join` -> clone hundreds. kind='white' = bumpy white blood cell (same unit diameter, use size ~1.7).
make(k, color='#D92B35', kind='red')"""
import math


def make(k, color="#D92B35", kind="red"):
    root = k.empty(name="bloodcell")
    n = 40
    if kind == "white":
        vs, fs, m = [], [], 28
        for j in range(m + 1):
            b = math.pi * j / m
            for i in range(2 * m):
                a = math.pi * i / m
                x, y, z = math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)
                r = 0.5 * (1 + 0.05 * math.sin(9 * x + 2) * math.sin(8 * y) + 0.05 * math.sin(10 * z + 5 * x) * math.cos(9 * y))
                vs.append((r * x, r * y, r * z))
        for j in range(m):
            for i in range(2 * m):
                q = (i + 1) % (2 * m)
                fs.append((j * 2 * m + i, (j + 1) * 2 * m + i, (j + 1) * 2 * m + q, j * 2 * m + q))
        o = k.mesh(vs, fs, "#EDE6FF", parent=root, finish=False)
    else:
        # z(x) = 1/2 sqrt(1-x^2) (0.207 + 2.003 x^2 - 1.123 x^4), x = r/R, z in units of R
        prof = []
        for j in range(17):
            x = math.sin(math.pi / 2 * j / 16)
            prof.append((0.5 * x, 0.25 * math.sqrt(max(0, 1 - x * x)) * (0.207 + 2.003 * x * x - 1.123 * x ** 4)))
        prof = prof + [(r, -z) for r, z in reversed(prof[:-1])]
        vs = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
        fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(prof) - 1) for i in range(n)]
        o = k.mesh(vs, fs, color, parent=root, finish=False)
    for p in o.data.polygons:
        p.use_smooth = True
    return root
