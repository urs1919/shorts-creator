"""Tear-off calendar page/block facing -Y, 2 wide, 2.4 tall. Origin center bottom. Red month bar, big day, year, rings.
block=False gives a single loose sheet (no rings, no wooden back) for flying pages: `k.join` it.
make(k, month='JANUAR', day='1', year='2027', color='red', block=True)"""


def make(k, color="red", month="JANUAR", day="1", year="2027", block=True):
    root = k.empty(name="calendar")
    t = 0.12 if block else 0.012
    if block:
        k.add("cube", "#A96C3A", loc=(0, 0.17, 1.2), size=(1.1, 0.06, 1.32), parent=root)
        for x in (-0.55, 0.55):
            k.add("torus", "ink", loc=(x, 0, 2.4), size=0.13, rot=(0, 90, 0), parent=root, finish=False, major_radius=1, minor_radius=0.22)
    k.add("cube", "paper", loc=(0, 0, 0.92), size=(1, t, 0.92), parent=root, finish=False)
    k.add("cube", color, loc=(0, 0, 2.12), size=(1, t * 1.02, 0.28), parent=root, finish=False)
    for s, c, z, sz in ((month, "white", 2.12, min(0.42, 2.45 / len(month))), (day, "ink", 1.13, 1.35), (year, color, 0.3, 0.44)):
        k.text(s, c, loc=(0, -t - 0.012, z), size=sz, extrude=0.01, face=False, outline=False, parent=root)
    return root
