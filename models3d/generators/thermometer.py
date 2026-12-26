"""Big toy thermometer, front -Y. Origin at base; tube from z=1.6 to 9 (1.4 wide). Two shelves on the right.
Pivot `column`: scale z 0..1 = red column from z=1.6 to z=9. make(k, marks=((5.6,'orange'),(7.6,'yellow'))) marks = shelf heights/colors"""


def make(k, marks=((5.6, "orange"), (7.6, "yellow"))):
    root = k.empty(name="thermometer")
    k.add("cylinder", "#5B4B8A", loc=(0, 0, 0.12), size=(1.7, 1.2, 0.12), parent=root)
    k.add("cube", "white", loc=(0, 0.35, 5.2), size=(1.05, 0.2, 4.6), parent=root)
    k.add("sphere", k.glow("#FF3B30", 1.4), loc=(0, -0.05, 1.2), size=0.72, parent=root, finish=False)
    k.add("sphere", k.glass("white", 0.25), loc=(0, -0.05, 1.2), size=0.9, parent=root, finish=False)
    c = k.empty(loc=(0, -0.05, 1.6), name="column", parent=root)
    k.add("cylinder", k.glow("#FF3B30", 1.4), loc=(0, 0, 3.7), size=(0.27, 0.27, 3.7), parent=c, finish=False)
    k.add("cylinder", k.glass("white", 0.25), loc=(0, -0.05, 5.4), size=(0.42, 0.42, 3.9), parent=root, finish=False)
    k.add("sphere", "white", loc=(0, 0, 9.3), size=(0.46, 0.46, 0.3), parent=root, finish=False)
    for i in range(18):
        z = 2.4 + i * 0.4
        k.add("cube", "ink", loc=(-0.78, 0.13, z), size=(0.2 if i % 2 == 0 else 0.11, 0.03, 0.03), parent=root, finish=False)
    for z, col in marks:
        k.add("cube", col, loc=(2.0, -0.3, z), size=(1.5, 0.8, 0.1), parent=root)
        k.add("cube", col, loc=(0.0, -0.52, z), size=(0.5, 0.04, 0.05), parent=root, finish=False)
    return root
