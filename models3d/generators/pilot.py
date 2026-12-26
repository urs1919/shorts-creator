"""Seated jet pilot (helmet, visor, oxygen mask, flight suit, harness), faces +X, ~1.05 tall seated.
Origin under the seat bone (sit it on an ejectseat at ejectseat.PILOT). Pivots: head, arm_l/arm_r (shoulder;
default hangs down, rot Y negative = forward), leg_l/leg_r (hip; thigh points +X, rot Y negative = lifts),
knee_l/knee_r (inside the legs; shin hangs down), garter_l/garter_r (orange leg straps on the shins).
make(k, color='green', helmet='white', accent='orange', visor='ink')"""


def make(k, color="green", helmet="white", accent="orange", visor="ink"):
    root = k.empty(name="pilot")
    suit = k.pattern(color, "teal", kind="noise", scale=3.0, amount=0.15, seed=2)
    # torso + harness + life vest
    k.add("sphere", suit, loc=(0.0, 0, 0.36), size=(0.17, 0.21, 0.3), rot=(0, -8, 0), parent=root)
    k.add("sphere", accent, loc=(0.06, 0, 0.42), size=(0.13, 0.19, 0.18), rot=(0, -8, 0), parent=root)
    for s in (-1, 1):
        k.add("cube", "ink", loc=(0.17, s * 0.08, 0.38), size=(0.015, 0.025, 0.2), rot=(0, -8, 0), parent=root,
              finish=False)
    k.add("cube", "grey", loc=(0.18, 0, 0.26), size=(0.02, 0.06, 0.05), parent=root, finish=False)  # buckle
    # head: helmet, stripe, visor, oxygen mask + hose
    hp = k.empty(loc=(-0.02, 0, 0.66), name="head", parent=root)
    k.add("sphere", helmet, loc=(0, 0, 0.17), size=(0.19, 0.17, 0.19), parent=hp)
    k.add("cube", accent, loc=(-0.01, 0, 0.35), size=(0.15, 0.03, 0.025), rot=(0, -10, 0), parent=hp,
          finish=False)
    k.add("sphere", visor, loc=(0.13, 0, 0.2), size=(0.08, 0.15, 0.07), parent=hp)
    k.add("sphere", "white", loc=(0.19, -0.06, 0.23), size=(0.015, 0.03, 0.015), parent=hp, finish=False)
    k.add("cylinder", "grey", loc=(0.17, 0, 0.06), size=(0.06, 0.06, 0.05), rot=(0, 90, 0), parent=hp)
    k.add("cylinder", "ink", loc=(0.17, -0.07, -0.04), size=(0.02, 0.02, 0.1), rot=(30, 0, 0), parent=hp,
          finish=False)
    # arms
    for side, y in (("l", 0.2), ("r", -0.2)):
        a = k.empty(loc=(0.0, y, 0.55), name=f"arm_{side}", parent=root)
        k.add("cylinder", suit, loc=(0, 0, -0.17), size=(0.055, 0.055, 0.17), parent=a)
        k.add("sphere", "ink", loc=(0, 0, -0.36), size=0.06, parent=a)          # glove
    # legs: thigh forward, knee, shin down, boot, garter
    for side, y in (("l", 0.1), ("r", -0.1)):
        lg = k.empty(loc=(0.05, y, 0.1), name=f"leg_{side}", parent=root)
        k.add("cylinder", suit, loc=(0.2, 0, 0), size=(0.075, 0.075, 0.2), rot=(0, 90, 0), parent=lg)
        kn = k.empty(loc=(0.4, 0, 0), name=f"knee_{side}", parent=lg)
        k.add("sphere", suit, size=0.08, parent=kn)
        k.add("cylinder", suit, loc=(0, 0, -0.2), size=(0.065, 0.065, 0.2), parent=kn)
        k.add("sphere", "ink", loc=(0.06, 0, -0.42), size=(0.12, 0.075, 0.055), parent=kn)
        g = k.empty(loc=(0, 0, -0.27), name=f"garter_{side}", parent=kn)
        k.add("torus", accent, size=0.075, parent=g, major_radius=1.0, minor_radius=0.25)
    return root
