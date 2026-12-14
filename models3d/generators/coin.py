"""Euro-style coin lying flat, embossed rim and symbol. make(k, radius=0.5, color='yellow', symbol='€')"""


def make(k, color="yellow", radius=0.5, symbol="€"):
    root = k.empty(name="coin")
    k.add("cylinder", color, size=(radius, radius, radius * 0.12), parent=root)
    k.add("torus", "orange", loc=(0, 0, radius * 0.1), size=(radius * 0.92, radius * 0.92, radius * 0.6), parent=root,
          major_radius=1.0, minor_radius=0.06)
    t = k.text(symbol, "orange", loc=(0, 0, radius * 0.12), size=radius * 0.9, rot=(0, 0, 0), face=False,
               extrude=0.05, outline=False, parent=root)
    return root
