"""Ejection seat, faces +X (pilot looks toward +X), ~1.5 tall. Origin at the bottom of the rocket pack.
A `pilot` model sits at PILOT = (0.06, 0, 0.36) (same size as the seat).
Pivots: flame (main rocket, points down; hidden unless flame=True: key its scale to show), vernier + vernier_flame
(small steering nozzle under the front; flame hidden), gyro (side disk, spin around local Y), drogue (top of the
headbox: drogue chute comes out here), catapult (top of the catapult tube behind the seat), handle (firing loop).
make(k, color='grey', cushion='blue', accent='orange', flame=False)"""

PILOT = (0.06, 0.0, 0.36)


def _flame(k, parent, r, h):
    k.add("cone", k.glow("orange", 3.5), loc=(0, 0, -h), size=(r, r, h), rot=(180, 0, 0), parent=parent,
          finish=False)
    k.add("cone", k.glow("yellow", 5.0), loc=(0, 0, -h * 0.55), size=(r * 0.55, r * 0.55, h * 0.55),
          rot=(180, 0, 0), parent=parent, finish=False)


def make(k, color="grey", cushion="blue", accent="orange", flame=False):
    root = k.empty(name="ejectseat")
    hazard = k.pattern("yellow", "ink", kind="stripes", scale=9.0, amount=0.45, stripes_axis="X")
    # rocket pack under the pan, nozzle + flame
    k.add("cube", "ink", loc=(0.0, 0, 0.1), size=(0.3, 0.26, 0.09), parent=root)
    k.add("cylinder", color, loc=(0.0, 0, 0.1), size=(0.09, 0.09, 0.27), rot=(90, 0, 0), parent=root)
    k.add("cone", "grey", loc=(-0.02, 0, -0.02), size=(0.09, 0.09, 0.05), parent=root)
    fl = k.empty(loc=(-0.02, 0, -0.06), name="flame", parent=root)
    _flame(k, fl, 0.12, 0.5)
    if not flame:
        fl.scale = (1e-4,) * 3
    vn = k.empty(loc=(0.26, 0, 0.02), name="vernier", parent=root)
    k.add("cone", accent, loc=(0, 0, -0.02), size=(0.045, 0.045, 0.05), parent=vn)
    vf = k.empty(loc=(0, 0, -0.06), name="vernier_flame", parent=vn)
    _flame(k, vf, 0.05, 0.22)
    vf.scale = (1e-4,) * 3
    # gyro on the side of the pack
    gy = k.empty(loc=(0.05, -0.29, 0.1), name="gyro", parent=root)
    k.add("cylinder", "teal", size=(0.085, 0.085, 0.02), rot=(90, 0, 0), parent=gy)
    k.add("cube", "white", loc=(0, -0.022, 0), size=(0.075, 0.004, 0.012), parent=gy, finish=False)
    k.add("torus", "ink", size=0.09, rot=(90, 0, 0), parent=gy, major_radius=1.0, minor_radius=0.12)
    # seat pan + cushion + bucket sides
    k.add("cube", color, loc=(0.02, 0, 0.25), size=(0.3, 0.27, 0.06), parent=root)
    k.add("cube", cushion, loc=(0.05, 0, 0.33), size=(0.26, 0.23, 0.035), parent=root)
    for s in (-1, 1):
        k.add("cube", color, loc=(0.0, s * 0.29, 0.38), size=(0.3, 0.025, 0.13), parent=root)
        k.add("cube", accent, loc=(0.2, s * 0.3, 0.44), size=(0.06, 0.02, 0.03), parent=root)  # side levers
    # backrest + cushion, slightly reclined
    k.add("cube", color, loc=(-0.3, 0, 0.82), size=(0.06, 0.28, 0.5), rot=(0, -8, 0), parent=root)
    k.add("cube", cushion, loc=(-0.24, 0, 0.78), size=(0.03, 0.23, 0.42), rot=(0, -8, 0), parent=root)
    for z in (0.62, 0.95):                                                         # harness straps
        k.add("cube", accent, loc=(-0.205, 0, z), size=(0.012, 0.2, 0.025), rot=(0, -8, 0), parent=root,
              finish=False)
    # guide rails + catapult tube behind the seat
    for s in (-1, 1):
        k.add("cube", "ink", loc=(-0.42, s * 0.21, 0.78), size=(0.035, 0.035, 0.72), rot=(0, -8, 0), parent=root)
    k.add("cylinder", "grey", loc=(-0.46, 0, 0.7), size=(0.06, 0.06, 0.6), rot=(0, -8, 0), parent=root)
    k.empty(loc=(-0.55, 0, 1.3), name="catapult", parent=root)
    # headbox (drogue container) + canopy breakers + headrest pad
    k.add("cube", accent, loc=(-0.39, 0, 1.43), size=(0.12, 0.24, 0.15), rot=(0, -8, 0), parent=root)
    k.add("cube", hazard, loc=(-0.37, 0, 1.38), size=(0.125, 0.245, 0.03), rot=(0, -8, 0), parent=root,
          finish=False)
    k.add("cube", cushion, loc=(-0.27, 0, 1.36), size=(0.03, 0.16, 0.09), rot=(0, -8, 0), parent=root)
    for s in (-1, 1):
        k.add("cone", "ink", loc=(-0.37, s * 0.12, 1.62), size=(0.035, 0.035, 0.06), parent=root)
    k.empty(loc=(-0.42, 0, 1.6), name="drogue", parent=root)
    # firing handle between the knees (yellow-black loop)
    hd = k.empty(loc=(0.34, 0, 0.36), name="handle", parent=root)
    k.add("torus", hazard, size=(0.075, 0.075, 0.075), rot=(0, 90, 0), parent=hd, major_radius=1.0,
          minor_radius=0.22)
    # emergency oxygen bottle
    k.add("cylinder", "green", loc=(-0.1, 0.32, 0.55), size=(0.04, 0.04, 0.12), parent=root)
    return root
