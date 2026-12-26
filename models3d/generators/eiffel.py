"""Eiffel Tower, 1 unit tall, origin at base center. ONE mesh (static): copy it with k.clone.
make(k, color='#B9784A', accent='#8D5A3B')"""


def make(k, color="#B9784A", accent="#8D5A3B"):
    r = k.empty(name="eiffel")
    prof = [(0.0, 0.19), (0.1, 0.148), (0.19, 0.115), (0.3, 0.078), (0.4, 0.055)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * w, sy * w, z) for z, w in prof], [0.036, 0.03, 0.026, 0.022, 0.02], color, parent=r, sides=4)
    for side in range(4):                               # X bracing on every face
        for (z0, w0), (z1, w1) in zip(prof, prof[1:]):
            for s in (-1, 1):
                a, b = (s * w0, -w0, z0), (-s * w1, -w1, z1)
                for _ in range(side):
                    a, b = (-a[1], a[0], a[2]), (-b[1], b[0], b[2])
                k.tube([a, b], 0.008, accent, parent=r, sides=4)
        arch = [(x, -0.16, 0.115 - 4.2 * x * x) for x in (-0.13, -0.09, -0.045, 0, 0.045, 0.09, 0.13)]
        for _ in range(side):
            arch = [(-p[1], p[0], p[2]) for p in arch]
        k.tube(arch, 0.012, accent, parent=r, sides=5)
    k.tube([(0, 0, 0.38), (0, 0, 0.6), (0, 0, 0.88)], [0.078, 0.042, 0.018], color, parent=r, sides=4)
    for z, w, h in ((0.19, 0.15, 0.014), (0.4, 0.09, 0.012), (0.88, 0.034, 0.014)):
        k.add("cube", accent, loc=(0, 0, z), size=(w, w, h), parent=r, finish=False)
        k.add("cube", color, loc=(0, 0, z + h * 1.6), size=(w * 0.9, w * 0.9, h * 0.7), parent=r, finish=False)
    k.tube([(0, 0, 0.88), (0, 0, 1.0)], [0.012, 0.004], accent, parent=r, sides=5)
    return k.join(r)
