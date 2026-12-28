"""Jupiter: swirling cloud bands and the Great Red Spot (lat -22, lon 0 faces -Y). Origin at center, one textured mesh.
make(k, radius=5, window=None, cut=0, face=False, storm=False, res=2048, seed=3)
window=(lon0, lon1, lat0, lat1) builds only that patch with its own sharp texture (close-ups of the spot).
cut = half-angle of a wedge removed toward -Y: shows the inside (gas -> liquid -> metallic -> core, no hard borders); pivot `core`.
storm=True puts a turning copy of the spot on top: rotate it with the material node "storm_rot" (material "jupiter_storm", input Rotation z).
face=True adds hidden eyes and a smile: pivots `eye_l/r`, `lid_l/r`, `smile` (scale 1 = visible)."""
import hashlib
import math
import tempfile
from pathlib import Path

import bpy
import numpy as np

BANDS = [(-90, "#8E7466"), (-66, "#A98C78"), (-56, "#CDB195"), (-47, "#B98E6A"), (-40, "#F0DDBE"), (-33, "#D9A06C"), (-28, "#F7E8CC"),
         (-20, "#EBCB9C"), (-16, "#B4613A"), (-10, "#C9764A"), (-6, "#F6E2BE"), (0, "#FFF3DC"), (5, "#F3D5A6"), (8, "#A9502F"),
         (15, "#C2663A"), (19, "#F1D9B2"), (25, "#FBEBD0"), (29, "#C78A5A"), (34, "#EED6B0"), (42, "#BF9470"), (50, "#D6BC9C"),
         (62, "#A58A78"), (90, "#857068")]
SPOT = (0.0, -22.0, 12.5, 8.6)                                    # lon, lat, half width, half height in degrees


def _hex(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def _noise(x, y, z, seed):
    """3D gradient noise, about -1..1"""
    r = np.random.RandomState(seed)
    perm = r.permutation(256).astype(np.int32)
    perm = np.concatenate([perm, perm, perm[:2]])
    g = r.normal(size=(256, 3)).astype(np.float32)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    xi, yi, zi = (np.floor(a).astype(np.int32) for a in (x, y, z))
    fx, fy, fz = x - xi, y - yi, z - zi
    u, v, w = (f * f * f * (f * (f * 6 - 15) + 10) for f in (fx, fy, fz))
    out = 0
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1):
                h = perm[perm[perm[(xi + i) & 255] + ((yi + j) & 255)] + ((zi + l) & 255)]
                d = g[h, 0] * (fx - i) + g[h, 1] * (fy - j) + g[h, 2] * (fz - l)
                out = out + (u if i else 1 - u) * (v if j else 1 - v) * (w if l else 1 - w) * d
    return out * 1.6


def _spiral(dx, dy, seed):
    d = np.sqrt(dx * dx + dy * dy)
    sw = np.arctan2(dy, dx) + 5.0 * np.log(np.maximum(d, 0.03))
    sp = _noise(np.cos(sw) * 2.2 + 9, np.sin(sw) * 2.2 + 9, d * 7 + 9, seed + 11) + 0.5 * _noise(np.cos(sw) * 5 + 9, np.sin(sw) * 5 + 9, d * 17 + 9, seed + 12)
    red = _hex("#C5432A") * (1 + 0.38 * sp)[..., None] + np.clip(sp, 0, 1)[..., None] * np.array([0.14, 0.13, 0.08], np.float32)
    return np.clip(red * (1 - 0.25 * np.exp(-(d / 0.3) ** 2))[..., None], 0, 1).astype(np.float32)


def _texture(window, W, H, seed):
    key = hashlib.md5(repr((window, W, H, seed, BANDS, SPOT, Path(__file__).read_text())).encode()).hexdigest()[:16]
    fn = Path(tempfile.gettempdir()) / f"sk_jupiter_{key}.npy"
    if fn.exists():
        return np.load(fn)
    lo0, lo1, la0, la1 = window
    lon, lat = np.meshgrid(np.linspace(lo0, lo1, W, dtype=np.float32), np.linspace(la0, la1, H, dtype=np.float32))

    def at(f, fz, s, lon, lat):                                     # noise on the sphere, squeezed in latitude = streaks
        a, b = np.radians(lon), np.radians(lat)
        return _noise(np.cos(b) * np.sin(a) * f + 40, np.cos(b) * np.cos(a) * f + 40, np.sin(b) * fz + 40, seed + s)
    # curl-like flow: walk back along eddies, so the bands curl into each other
    psi = at(9, 22, 1, lon, lat) + 0.5 * at(20, 46, 2, lon, lat) + 0.25 * at(44, 90, 3, lon, lat)
    gy, gx = np.gradient(psi, (la1 - la0) / H, (lo1 - lo0) / W)
    full = lo1 - lo0 >= 359
    X, Y = lon.copy(), lat.copy()
    for _ in range(14):
        i = (X - lo0) / (lo1 - lo0) * (W - 1)
        i = (i.astype(np.int32) % W) if full else np.clip(i.astype(np.int32), 0, W - 1)
        j = np.clip(((Y - la0) / (la1 - la0) * (H - 1)).astype(np.int32), 0, H - 1)
        X += 0.62 * gy[j, i]
        Y -= 0.42 * gx[j, i]
    # flow around the spot
    dx, dy = (lon - SPOT[0]) / SPOT[2], (lat - SPOT[1]) / SPOT[3]
    d = np.sqrt(dx * dx + dy * dy)
    push = np.exp(-np.maximum(d - 0.9, 0) * 1.5)
    Y = Y + np.sign(dy) * push * 6.5 * np.exp(-np.abs(dy) * 0.5)
    c = np.stack([np.interp(Y, [b[0] for b in BANDS], [_hex(b[1])[q] for b in BANDS]) for q in range(3)], -1).astype(np.float32)
    streak = at(7, 95, 5, X, Y) + 0.6 * at(26, 170, 6, X, Y)
    c *= (1 + 0.17 * streak)[..., None]
    c += (np.clip(at(16, 60, 7, X, Y) - 0.25, 0, 1) * 0.55)[..., None] * (np.array([1, 0.96, 0.88], np.float32) - c)
    # the spot: pale collar, red spiral inside
    collar = np.exp(-((d - 1.13) / 0.13) ** 2)[..., None]
    c = c * (1 - 0.85 * collar) + 0.85 * collar * _hex("#FFF0D6")
    red = _spiral(dx, dy, seed)
    m = np.clip((1.04 - d) / 0.1, 0, 1)[..., None]
    c = np.clip(c * (1 - m) + red * m, 0, 1).astype(np.float32)
    np.save(fn, c)
    return c


def _image(name, rgb):
    H, W = rgb.shape[:2]
    im = bpy.data.images.new(name, W, H)
    px = np.ones((H, W, 4), np.float32)
    px[..., :3] = rgb
    im.pixels.foreach_set(px.ravel())
    im.update()
    im.pack()
    return im


def _imat(k, name, im, emit=0.0):
    from looks._nodes import new_mat, output
    m, nt = new_mat(name)
    uv, tx = nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeTexImage")
    uv.uv_map = "UV"
    tx.image = im
    nt.links.new(uv.outputs[0], tx.inputs[0])
    if emit:
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs[1].default_value = emit
        nt.links.new(tx.outputs[0], e.inputs[0])
        output(nt, e.outputs[0])
    else:
        output(nt, k.look.shade(k, nt, tx.outputs[0], "obj"))
    return m


def _uvmesh(k, vs, uvs, fs, mat, parent):
    o = k.mesh(vs, fs, mat, parent=parent, finish=False)
    lay = o.data.uv_layers.new(name="UV")
    for p in o.data.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            lay.data[li].uv = uvs[o.data.loops[li].vertex_index]
    return o


def make(k, radius=5.0, window=None, cut=0, face=False, storm=False, res=2048, seed=3):
    R, root = radius, k.empty(name="jupiter")
    win = window or (-180, 180, -90, 90)
    lo0, lo1, la0, la1 = win
    W = res
    H = int(W * (la1 - la0) / (lo1 - lo0))
    mat = _imat(k, "jupiter", _image("jupiter", _texture(win, W, H, seed)))
    a0, a1 = (cut, 360 - cut) if cut else (lo0, lo1)
    n, m, vs, uvs = 128, 72, [], []
    for j in range(m + 1):
        la = math.radians(la0 + (la1 - la0) * j / m)
        for i in range(n + 1):
            ld = a0 + (a1 - a0) * i / n
            lo = math.radians(ld)
            vs.append((R * math.cos(la) * math.sin(lo), -R * math.cos(la) * math.cos(lo), R * 0.94 * math.sin(la)))   # flattened by its spin
            uvs.append(((ld - lo0) / (lo1 - lo0), j / m))
    fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    _uvmesh(k, vs, uvs, fs, mat, root)
    if storm:
        g = np.linspace(-1.02, 1.02, 1024, dtype=np.float32)
        sm = _imat(k, "jupiter_storm", _image("jupiter_storm", _spiral(*np.meshgrid(g, g), seed)))
        nt = sm.node_tree
        tx = next(q for q in nt.nodes if q.type == "TEX_IMAGE")
        uv = next(q for q in nt.nodes if q.type == "UVMAP")
        c0, mp, c1 = nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeVectorMath")
        mp.name = "storm_rot"
        c0.inputs[1].default_value, c1.inputs[1].default_value = (-0.5, -0.5, 0), (0.5, 0.5, 0)
        for x, y in ((uv.outputs[0], c0.inputs[0]), (c0.outputs[0], mp.inputs["Vector"]), (mp.outputs[0], c1.inputs[0]), (c1.outputs[0], tx.inputs[0])):
            nt.links.new(x, y)
        vs, uvs, na, nr = [], [], 96, 20
        for j in range(nr + 1):
            for i in range(na):
                t, d = 2 * math.pi * i / na, 0.99 * j / nr
                lo, la = math.radians(SPOT[0] + SPOT[2] * d * math.cos(t)), math.radians(SPOT[1] + SPOT[3] * d * math.sin(t))
                q = R * 1.0012
                vs.append((q * math.cos(la) * math.sin(lo), -q * math.cos(la) * math.cos(lo), 0.94 * q * math.sin(la)))
                uvs.append((0.5 + d * math.cos(t) / 2.04, 0.5 + d * math.sin(t) / 2.04))
        o = _uvmesh(k, vs, uvs, [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr) for i in range(na)], sm, root)
        o.visible_shadow = False
    if cut:
        # polar texture: u = angle, v = radius; one smooth gradient, because there are no hard borders inside
        A, Q = 512, 512
        an, r = np.meshgrid(np.linspace(-math.pi / 2, math.pi / 2, A, dtype=np.float32), np.linspace(0, 1, Q, dtype=np.float32))
        wob = 0.05 * _noise(np.cos(an) * r * 5 + 9, np.sin(an) * r * 5 + 9, r * 0 + 3.3, 21) + 0.02 * _noise(np.cos(an) * r * 16 + 9, np.sin(an) * r * 16 + 9, r * 0 + 5.3, 22)
        q = np.clip(r + wob * np.clip((0.97 - r) * 8, 0, 1), 0, 1)
        stops = [(0, "#FFF6CF"), (0.12, "#FFE58A"), (0.3, "#FFB02E"), (0.5, "#F0682A"), (0.7, "#B93A3A"), (0.84, "#8A3550"), (0.93, "#C98A66"), (0.975, "#F3D9B0"), (1, "#FFF0D6")]
        rgb = np.stack([np.interp(q, [s[0] for s in stops], [_hex(s[1])[c] for s in stops]) for c in range(3)], -1).astype(np.float32)
        im = _imat(k, "jupiter_in", _image("jupiter_in", rgb), emit=1.0)
        for s in (-1, 1):
            c = math.radians(s * cut)
            dx, dy = math.sin(c), -math.cos(c)
            vs, uvs, na, nr = [], [], 64, 24
            for j in range(nr + 1):
                for i in range(na + 1):
                    a, rr = math.pi * (i / na - 0.5), R * j / nr
                    vs.append((dx * rr * math.cos(a), dy * rr * math.cos(a), 0.94 * rr * math.sin(a)))
                    uvs.append((i / na, min(0.998, max(0.002, j / nr))))
            _uvmesh(k, vs, uvs, [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(nr) for i in range(na)], im, root)
        co = k.empty(name="core", parent=root)
        k.add("sphere", k.glow("#FFF3C0", 2.2), size=R * 0.13, parent=co, finish=False)
    if face:
        for s, x in (("l", -1), ("r", 1)):
            e = k.empty(loc=(x * R * 0.33, -R * 0.93, R * 0.2), name=f"eye_{s}", parent=root)
            k.orient(e, (x * 0.33, -0.93, 0.2))
            k.add("sphere", "white", size=(R * 0.17, R * 0.2, R * 0.07), parent=e, finish=False)
            k.add("sphere", "ink", loc=(0, 0, R * 0.045), size=(R * 0.085, R * 0.105, R * 0.045), parent=e, finish=False)
            k.add("sphere", k.glow("white", 1.5), loc=(-R * 0.03, R * 0.045, R * 0.085), size=R * 0.022, parent=e, finish=False)
            l = k.empty(name=f"lid_{s}", parent=e)
            k.add("sphere", "#E2B586", size=(R * 0.185, R * 0.215, R * 0.105), parent=l, finish=False)
        sm = k.empty(name="smile", parent=root)
        pts = []
        for i in range(13):
            lo, la = math.radians(-13 + 26 * i / 12), math.radians(-3.5 - 5.5 * math.cos(math.pi * (i / 12 - 0.5)))
            pts.append((1.01 * R * math.cos(la) * math.sin(lo), -1.01 * R * math.cos(la) * math.cos(lo), 0.94 * 1.01 * R * math.sin(la)))
        k.tube(pts, [R * 0.012] + [R * 0.022] * 11 + [R * 0.012], "ink", parent=sm)
    return root
