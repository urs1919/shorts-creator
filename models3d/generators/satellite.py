"""Small satellite, origin at the center, ~6 wide: gold foil box, dish toward -Y, two solar wings along X. Static (cloneable via k.join).
make(k, color='#E9B44C', panel='#2456C7')"""


def make(k, color="#E9B44C", panel="#2456C7"):
    r = k.empty(name="satellite")
    k.add("cube", k.pattern(color, "#D49A2E", "noise", scale=4, amount=0.45), size=(0.55, 0.5, 0.75), parent=r)
    for z in (-0.78, 0.78):
        k.add("cube", "white", loc=(0, 0, z), size=(0.6, 0.55, 0.07), parent=r)
    k.add("cone", "white", loc=(0, -0.75, 0.15), rot=(-90, 0, 0), size=1, parent=r, radius1=0.52, radius2=0.12, depth=0.25)
    k.tube([(0, -0.5, 0.15), (0, -1.15, 0.15)], 0.025, "grey", parent=r)
    k.add("sphere", k.glow("red", 4), loc=(0, -1.17, 0.15), size=0.06, parent=r, finish=False)
    for s in (-1, 1):
        k.tube([(s * 0.5, 0, 0), (s * 1.0, 0, 0)], 0.05, "grey", parent=r)
        k.add("cube", "white", loc=(s * 1.95, 0, 0), size=(0.98, 0.03, 0.56), parent=r)
        for i in range(4):
            for z in (-0.27, 0.27):
                k.add("cube", panel, loc=(s * (1.23 + i * 0.48), -0.03, z), size=(0.21, 0.02, 0.235), parent=r, finish=False)
    return r
