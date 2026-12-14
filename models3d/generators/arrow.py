"""Chunky 3D arrow pointing +X (rotate as needed). Origin at tail. make(k, length=2, color='red')"""


def make(k, color="red", length=2.0, width=0.25):
    root = k.empty(name="arrow")
    k.add("cube", color, loc=(length * 0.4, 0, 0), size=(length * 0.4, width / 2, width / 2), parent=root)
    k.add("cone", color, loc=(length * 0.85, 0, 0), size=(width * 1.1, width * 1.1, length * 0.15), rot=(0, 90, 0),
          vertices=4, parent=root)
    return root
