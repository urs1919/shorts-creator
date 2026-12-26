"""Air molecule (O2 / N2 style): two glossy atoms fused along X, with highlights. Origin at the center.
make(k, r=0.3, color='sky', accent='white', gap=0.75)  gap = atom distance in radii"""


def make(k, r=0.3, color="sky", accent="white", gap=0.75):
    root = k.empty(name="molecule")
    for s in (-1, 1):
        x = s * r * gap
        k.add("sphere", color, loc=(x, 0, 0), size=r, parent=root)
        k.add("sphere", accent, loc=(x - r * 0.3, -r * 0.8, r * 0.45), size=(r * 0.2, r * 0.09, r * 0.14),
              rot=(-30, 30, 0), parent=root, finish=False)
        k.add("sphere", accent, loc=(x + r * 0.05, -r * 0.92, r * 0.1), size=(r * 0.07, r * 0.04, r * 0.07),
              parent=root, finish=False)
    k.add("cylinder", color, loc=(0, 0, 0), size=(r * 0.55, r * 0.55, r * gap), rot=(0, 90, 0), parent=root,
          finish=False)
    return root
