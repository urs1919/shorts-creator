"""Stack/column of sheets with visible layer stripes. Origin at the BASE -> k.grow(obj, t0, t1, (1,1,N)) grows it upward.
make(k, w=2.1, d=2.97, h=1.0, layers=10, color='paper', stripe='grey')"""


def make(k, color="paper", w=2.1, d=2.97, h=1.0, layers=10, stripe="grey"):
    root = k.empty(name="tower")
    k.add("cube", color, loc=(0, 0, h / 2), size=(w / 2, d / 2, h / 2), parent=root)
    for i in range(1, layers):
        z = h * i / layers
        k.add("cube", stripe, loc=(0, -d / 2 - 0.004, z), size=(w / 2 * 0.98, 0.006, 0.012), parent=root, finish=False)
    return root
