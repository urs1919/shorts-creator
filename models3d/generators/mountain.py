"""Mountain with snow cap (faceted cone). Origin at base. make(k, h=4, r=3, color='grey', snow='white', seed=0)"""


def make(k, color="grey", h=4.0, r=3.0, snow="white", seed=0):
    root = k.empty(name="mountain")
    k.add("cone", color, loc=(0, 0, h / 2), size=(r, r, h / 2), parent=root, vertices=7)
    k.add("cone", snow, loc=(0, 0, h * 0.86), size=(r * 0.29, r * 0.29, h * 0.15), parent=root, vertices=7)
    return root
