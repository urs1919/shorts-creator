"""Water drop (teardrop, tip up) with highlight. Origin at center of the round part. make(k, r=0.5, color='blue')"""


def make(k, r=0.5, color="blue"):
    root = k.empty(name="droplet")
    k.add("sphere", color, size=r, parent=root)
    k.add("cone", color, loc=(0, 0, r * 0.95), size=(r * 0.78, r * 0.78, r * 0.85), parent=root)
    k.add("sphere", "white", loc=(-r * 0.4, -r * 0.72, r * 0.35), size=(r * 0.14, r * 0.06, r * 0.24),
          rot=(0, 25, 0), parent=root, finish=False)
    return root
