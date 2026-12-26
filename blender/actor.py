"""Helpers for scenes: `from actor import Actor, geo` (see docs/kit-api.md)."""
import math

from mathutils import Vector


def geo(lon, lat, r=1.0):
    """Position of a place on the `earthmap` model (degrees), relative to its center."""
    a, b = math.radians(lon), math.radians(lat)
    return Vector((math.cos(b) * math.sin(a), -math.cos(b) * math.cos(a), math.sin(b))) * r


class Actor:
    """Acting `hero` character: poses, looks, gasps, points and blinks."""
    ROT = ("head", "arm_l", "arm_r", "fore_l", "fore_r", "leg_l", "leg_r")

    def __init__(self, k, loc=(0, 0, 0), size=1.0, rot=(0, 0, 0), parent=None, model="hero", **kw):
        """model: "hero" or a model built on it (e.g. "diver", "astronaut")."""
        self.k = k
        self.r = k.model(model, loc=loc, size=size, rot=rot, **kw)
        if parent:
            self.r.parent = parent
        self.p = {n: k.part(self.r, n) for n in self.ROT + ("brow_l", "brow_r", "pupil_l", "pupil_r", "lid_l", "lid_r", "smile", "gasp", "finger_r")}
        self.home = {n: tuple(self.p[n].location) for n in ("brow_l", "brow_r", "pupil_l", "pupil_r")}
        self.last = {}

    def hold(self, t):
        """Repeat the last pose one frame before a cut, else it already blends into the next one."""
        self.pose(t - 1 / self.k.fps, ease="linear", **self.last)

    def pose(self, t, ease="inout", brow=None, tilt=0, look=None, mouth=None, point=None, **rots):
        """brow: height, tilt: brow angle, look: (x, z) pupil offset, mouth: 0 smile, > 0 gasp size, point: index finger,
        **rots: arm_l=(x, y, z) in degrees, also head, arm_r, fore_l/r, leg_l/r."""
        k = self.k
        new = dict(rots, brow=brow, look=look, mouth=mouth, point=point)
        if brow is not None:
            new["tilt"] = tilt
        self.last = {**self.last, **{a: b for a, b in new.items() if b is not None}}
        for n, a in rots.items():
            k.key(self.p[n], t, rot=a, ease=ease)
        if brow is not None:
            for n, sg in (("brow_l", 1), ("brow_r", -1)):
                h = self.home[n]
                k.key(self.p[n], t, loc=(h[0], h[1], h[2] + brow), rot=(0, sg * tilt, 0), ease=ease)
        if look is not None:
            for n in ("pupil_l", "pupil_r"):
                h = self.home[n]
                k.key(self.p[n], t, loc=(h[0] + look[0], h[1] + abs(look[0]) * 0.3, h[2] + look[1]), ease=ease)
        if mouth is not None:
            k.key(self.p["smile"], t, scale=1 if mouth == 0 else 1e-4, ease="constant")
            k.key(self.p["gasp"], t, scale=1e-4 if mouth <= 0 else (0.7 + 0.4 * mouth, 1, mouth), ease="constant" if mouth <= 0 else ease)
        if point is not None:
            k.key(self.p["finger_r"], t, scale=1 if point else 1e-4, ease=ease)

    def blink(self, *ts):
        k = self.k
        for t in ts:
            for n in ("lid_l", "lid_r"):
                k.key(self.p[n], t - 0.07, scale=(1, 1, 0.05), ease="linear")
                k.key(self.p[n], t, scale=1, ease="linear")
                k.key(self.p[n], t + 0.09, scale=1e-4, ease="constant")
