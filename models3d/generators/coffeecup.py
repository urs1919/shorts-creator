"""Coffee mug with coffee and handle on a saucer with spoon. Origin at saucer base; ~1 unit mug height.
make(k, color='red', saucer=True)"""
import math


def make(k, color="red", saucer=True):
    root = k.empty(name="coffeecup")
    z0 = 0.0
    if saucer:
        k.add("cylinder", "white", loc=(0, 0, 0.04), size=(0.6, 0.6, 0.04), parent=root)
        k.add("torus", "white", loc=(0, 0, 0.12), size=(1, 1, 0.6), parent=root, finish=False, major_radius=0.95, minor_radius=0.07)
        k.add("cone", "white", loc=(0, 0, 0.09), size=(1, 1, 1), parent=root, finish=False, radius1=0.6, radius2=0.95, depth=0.07)
        z0 = 0.13
    prof = [(0.0, 0.0), (0.4, 0.0), (0.46, 0.05), (0.52, 0.5), (0.55, 1.0), (0.52, 1.03), (0.48, 1.0), (0.45, 0.8), (0.0, 0.8)]
    n, v, f = 40, [], []
    for r, z in prof:
        v += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z + z0) for i in range(n)]
    for j in range(len(prof) - 1):
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    m = k.mesh(v, f, color, parent=root)
    for p in m.data.polygons:
        p.use_smooth = True
    k.add("torus", "white", loc=(0, 0, z0 + 0.62), size=(1, 1, 1), parent=root, finish=False, major_radius=0.53, minor_radius=0.022)
    k.add("cylinder", "#4A2A18", loc=(0, 0, z0 + 0.86), size=(0.47, 0.47, 0.02), parent=root, finish=False)
    k.add("torus", "#B98556", loc=(0, 0, z0 + 0.88), size=(1, 1, 0.4), parent=root, finish=False, major_radius=0.42, minor_radius=0.03)
    k.tube([(0.5, 0, z0 + 0.8), (0.75, 0, z0 + 0.82), (0.86, 0, z0 + 0.6), (0.78, 0, z0 + 0.35), (0.49, 0, z0 + 0.25)],
           0.07, color, parent=root, sides=12, smooth=5)
    return root
