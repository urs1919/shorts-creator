"""Tiny low-poly person for crowds, 1 unit tall, origin at center. ONE mesh: make copies with k.clone.
make(k, color='red', skin='skin', hair='brown')"""


def make(k, color="red", skin="skin", hair="brown"):
    r = k.empty(name="minifig")
    lo = dict(segments=12, ring_count=8)
    for x in (-0.09, 0.09):
        k.tube([(x, 0, -0.18), (x * 1.4, 0, -0.5)], 0.075, "blue" if color != "blue" else "ink", parent=r, sides=8)
        k.tube([(x * 1.6, 0, 0.1), (x * 3.6, 0, 0.3)], 0.05, color, parent=r, sides=6)
        k.add("sphere", skin, loc=(x * 3.8, 0, 0.33), size=0.06, parent=r, finish=False, **lo)
    k.add("sphere", color, loc=(0, 0, -0.02), size=(0.18, 0.14, 0.24), parent=r, finish=False, **lo)
    k.add("sphere", skin, loc=(0, 0, 0.32), size=0.19, parent=r, finish=False, **lo)
    k.add("sphere", hair, loc=(0, 0.035, 0.37), size=(0.2, 0.19, 0.17), parent=r, finish=False, **lo)
    return k.join(r)
