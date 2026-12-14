"""Sheet of paper with ruled lines. make(k, w=2.1, d=2.97, thick=0.02, lines=True). Lies flat, origin at center bottom."""


def make(k, color="paper", w=2.1, d=2.97, thick=0.02, lines=True):
    root = k.empty(name="paper")
    s = k.add("cube", color, loc=(0, 0, thick / 2), size=(w / 2, d / 2, thick / 2), parent=root)
    if lines:
        for i in range(8):
            ln = k.add("cube", "blue", loc=(0, d * 0.35 - i * d * 0.09, thick + 0.002),
                       size=(w * 0.38, 0.008, 0.002), parent=root, finish=False)
    return root
