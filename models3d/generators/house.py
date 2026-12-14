"""Small house: walls, gable roof, door, windows, chimney. Origin at base, front faces -Y.
make(k, w=2, d=1.6, h=1.3, color='white', roof='red', seed=0)"""


def make(k, color="white", w=2.0, d=1.6, h=1.3, roof="red", seed=0):
    root = k.empty(name="house")
    k.add("cube", color, loc=(0, 0, h / 2), size=(w / 2, d / 2, h / 2), parent=root)
    rh = h * 0.6
    verts = [(-w / 2 - 0.12, -d / 2 - 0.12, h), (w / 2 + 0.12, -d / 2 - 0.12, h), (w / 2 + 0.12, d / 2 + 0.12, h),
             (-w / 2 - 0.12, d / 2 + 0.12, h), (-w / 2 - 0.12, 0, h + rh), (w / 2 + 0.12, 0, h + rh)]
    faces = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    r = k.mesh(verts, faces, roof, name="roof", parent=root)
    k.add("cube", "brown", loc=(0, -d / 2 - 0.01, h * 0.28), size=(w * 0.12, 0.02, h * 0.28), parent=root, finish=False)
    for x in (-w * 0.3, w * 0.3):
        k.add("cube", "sky", loc=(x, -d / 2 - 0.01, h * 0.6), size=(w * 0.1, 0.02, h * 0.12), parent=root, finish=False)
    k.add("cube", "brown", loc=(w * 0.25, d * 0.15, h + rh * 0.6), size=(0.12, 0.12, rh * 0.4), parent=root)
    return root
