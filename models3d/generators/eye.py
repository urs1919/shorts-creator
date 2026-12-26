"""Big cartoon eyeball looking along -Y, with iris, pupil, highlights, red veins and a blinking upper lid.
Origin at the eyeball center. Pivots: "iris" (iris + pupil disc, rotate to look around; scale its child "pupil"),
"lid" (lid hemisphere, rot X: -70 = open (default), 90 = closed). make(k, r=1.0, iris='blue', lid='skin')"""
import math


def _shell(k, r, color, parent, a0=0.0, a1=180.0, n=24, m=10):
    """Hemisphere shell around +Z."""
    verts, faces = [], []
    for i in range(m + 1):
        th = math.radians(90 * i / m)          # 0 = top pole
        for j in range(n + 1):
            ph = math.radians(a0 + (a1 - a0) * j / n)
            verts.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
    for i in range(m):
        for j in range(n):
            a = i * (n + 1) + j
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    return k.mesh(verts, faces, color, name="lid_shell", parent=parent)


def make(k, r=1.0, iris="blue", lid="skin"):
    root = k.empty(name="eye")
    k.add("sphere", "white", size=r, parent=root)
    # veins
    for i, a in enumerate((20, 150, 200, 330, 260)):
        ar = math.radians(a)
        k.add("cylinder", "red", loc=(math.cos(ar) * r * 0.62, -r * 0.78, math.sin(ar) * r * 0.62),
              size=(0.012 * r, 0.012 * r, 0.18 * r), rot=(90, a + 90, 0), parent=root, finish=False)
    piv = k.empty(name="iris", parent=root)
    face = k.empty(loc=(0, -r * 0.93, 0), name="iris_face", parent=piv)
    k.orient(face, (0, -1, 0))
    k.add("cylinder", k.pattern(iris, "white", kind="stripes", scale=20, amount=0.18), size=(0.42 * r, 0.42 * r, 0.06 * r),
          parent=face)
    pupil = k.empty(loc=(0, 0, 0.065 * r), name="pupil", parent=face)
    k.add("cylinder", "ink", size=(0.2 * r, 0.2 * r, 0.01 * r), parent=pupil, finish=False)
    k.add("sphere", "white", loc=(-0.14 * r, 0.14 * r, 0.09 * r), size=(0.08 * r, 0.08 * r, 0.03 * r), parent=face,
          finish=False)
    k.add("sphere", "white", loc=(0.1 * r, -0.1 * r, 0.09 * r), size=(0.035 * r, 0.035 * r, 0.015 * r), parent=face,
          finish=False)
    lid_piv = k.empty(name="lid", parent=root)
    _shell(k, r * 1.05, lid, lid_piv, a0=0, a1=360, n=32)
    lid_piv.rotation_euler = (math.radians(-70), 0, 0)
    return root
