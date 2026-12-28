"""Chessboard on a solid carved block, origin at floor center, playing surface at z=h. Each square is `sq` wide.
Helper: square(i, sq=0.5, h=0.5) -> center of field i (1 = front left, 8 = front right, 64 = back right).
make(k, sq=0.5, h=0.5, dark='#4B2F6E', light='#D9995A', frame='#7A4630', trim='#F2B632', base=True)"""


def square(i, sq=0.5, h=0.5):
    return ((i - 1) % 8 - 3.5) * sq, ((i - 1) // 8 - 3.5) * sq, h


def make(k, sq=0.5, h=0.5, dark="#4B2F6E", light="#D9995A", frame="#7A4630", trim="#F2B632", base=True):
    r = k.empty(name="chessboard")
    w = 4 * sq
    if base:
        k.add("cube", frame, loc=(0, 0, h * 0.45), size=(w * 1.0, w * 1.0, h * 0.42), parent=r)
        k.add("cube", "#5E3424", loc=(0, 0, h * 0.06), size=(w * 1.09, w * 1.09, h * 0.07), parent=r)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.add("cylinder", trim, loc=(sx * w, sy * w, h * 0.45), size=(sq * 0.16, sq * 0.16, h * 0.4), parent=r)
        for i in range(8):                                          # carved panels in front
            k.add("cube", "#8F5638", loc=((i - 3.5) * sq, -w * 1.0, h * 0.45), size=(sq * 0.38, 0.02 * w, h * 0.22), parent=r)
    k.add("cube", frame, loc=(0, 0, h - 0.07 * sq * 2), size=(w * 1.1, w * 1.1, 0.12 * sq), parent=r)
    for s in (-1, 1):
        k.add("cube", trim, loc=(0, s * w * 1.025, h - 0.02 * sq), size=(w * 1.05, w * 0.015, 0.05 * sq), parent=r)
        k.add("cube", trim, loc=(s * w * 1.025, 0, h - 0.02 * sq), size=(w * 0.015, w * 1.05, 0.05 * sq), parent=r)
    for i in range(1, 65):
        x, y, z = square(i, sq, h)
        c = dark if ((i - 1) % 8 + (i - 1) // 8) % 2 == 0 else light
        k.add("cube", c, loc=(x, y, z - 0.05 * sq), size=(sq * 0.49, sq * 0.49, 0.05 * sq), parent=r, finish=False)
    return k.join(r)
