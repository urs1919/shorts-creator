# 3D Kit API (compact reference: read this, not blender/kit.py)

Every video is a full 3D Blender scene: `videos/NNN-slug/scene.py` defines `build(k)`.
Units are free. Pick a scale per set (e.g. desk: 1 = 10 cm, city: 1 = 10 m) and build **sets far apart**
(x = 0, 400, 1200 …), then cut between them with shots. Camera looks along +Y by default: put things at y ≥ 0, camera at y < 0.

```python
def build(k):
    T = k.t                                   # T("Wort", seg="s2", nth=1, offset=0) -> seconds when spoken
    s2, s2_end = k.seg("s2")                  # segment start/end (s)
    k.stage((0,0,0), "cyc", "yellow", size=2) # backdrop: cyc | sky | space   -> handle.color(t, "red")
    obj = k.model("globe", loc=(0,0,1), radius=2)
    k.pop(obj, T("Erde"))
    k.shot(0.0, pos=(2,-8,1), look_at=(0,0,1), lens=28, drift=(0,1.5,0.5))
    k.shot(T("aber"), cut="whip", pos=(...), look_at=(...))
```

## Timeline
`k.t(word, nth=1, seg=None, offset=0)` · `k.seg(id)` → (start, end) · `k.duration` · `k.fps`. All times are in seconds.

## Building
| call | notes |
|---|---|
| `k.stage(origin, kind, color, size)` | `cyc` = studio floor + curved wall (shadows!), `sky` = flat dome, `space` = dark dome + stars. Returns handle with `.color(t, c)` (snap color = pattern interrupt). Sets must be ≥ r1+r2 apart (dome radius: cyc 130×size, sky/space 200×size); the kit warns otherwise. |
| `k.add(kind, color, loc, size, rot, parent)` | kind: cube sphere ico cylinder cone torus plane; size = scalar or (x,y,z) half-extents; rot in degrees |
| `k.model(name, color=None, loc, size, rot, **params)` | `models3d/generators/<name>.py` or `models3d/library/<name>.glb` (auto-restyled). See models3d/README.md |
| `k.title("BIS ZUM", t0, t1=None, y=0.30, x=-0.03, height=0.075, color="white", anim="slam"\|"pop"\|"none")` | **default for ALL on-screen words**: 3D title glued to the camera, always fully in frame, auto-shrinks to 80% width. y/x in frame fractions (0 = center, +0.5 = top); keep y ≥ 0.1 (captions below). Hidden after t1 |
| `k.counter(t0, t1, v0, v1, decimals, unit, prefix, screen=dict(y=0.3, t1=..., color=...))` | counting number (German format) + ticks. `screen=` → title-style (recommended); without it → world text (`color, loc, size`, pop/hide yourself) |
| `k.text("A", color, loc, size, face=True)` | extruded text **in the world** (labels on objects, signs). The checker warns if it gets cut off by the frame |
| `k.pattern(c1, c2, kind="noise"\|"stripes"\|"checker", scale, amount, seed)` | two-color material for `color=` of `k.add` (continents, spots, camo, stripes); works in every look |
| `k.orient(obj, direction)` | point the object's +Z along a direction (place things on a sphere surface) |
| `k.empty(loc, parent)` / `k.group(*objs, loc)` | pivots (hinges, orbits) |
| `k.mesh(verts, faces, color, loc)` | custom geometry |
| `k.glow(color, strength)` / `k.flat(color)` | emissive / unlit materials (`obj.data.materials.append(...)`) |
Colors: red orange yellow green teal blue purple pink white paper grey ink skin brown sky space (or hex).
Origins: generators document where their origin is (e.g. `tower` = base → `grow` makes it taller).

## Camera (the most important part for retention)
- `k.shot(t, pos, look_at, lens=35, drift=(0,0,0), aim_drift=(0,0,0), lens_end=None, ease="sine", cut="cut"|"whip", flash=False)`: hard cuts are silent, whips whoosh
  A new shot at time t holds until the next one. **The camera always moves**: drift moves the camera and aim_drift moves the target over the shot. lens_end defaults to a slow 6% push-in.
  `cut="whip"` = fast whip-pan into this shot (whoosh sfx). Swish sfx on hard cuts is automatic.
- `k.shake(t, strength=0.25, dur=0.4)` impact shake.
- Lens guide: 18–24 dramatic wide / low angle, 35 normal, 50–75 close-up/macro.

## Motion verbs (each adds a matching sfx and counts as a pacing "event")
| verb | effect |
|---|---|
| `k.pop(obj, t)` | hidden → scale in with overshoot |
| `k.slam(obj, t, shake=0.15)` | 3× → 1× in 0.2 s + thud + shake (hook words, reveals) |
| `k.drop(obj, t, height=4)` | falls in and bounces |
| `k.move(obj, t0, t1, to=/by=, ease)` | translate |
| `k.turn(obj, t0, t1, to=/by=(deg))` · `k.spin(obj, t0, t1, axis, turns)` | rotate |
| `k.grow(obj, t0, t1, to)` | scale (riser sfx) |
| `k.squash(obj, t)` | jelly squash on impact |
| `k.vanish(obj, t)` | shrink away |
| `k.bob(obj, t0, t1, amp)` | idle float |
| `k.burst(t, loc, n, colors, radius)` | confetti/debris burst |
| `k.key(obj, t, loc=, rot=, scale=, ease=)` | raw keyframe. ease: out in inout pop bounce elastic expo linear constant sine |
| `k.sfx(name, t, db)` | extra sound: pop tick click whoosh swish thud ding correct wrong scribble paper riser |
Hiding: `k.key(obj, t, scale=1e-4, ease="constant")` (key the visible scale 1 frame earlier, else it shrinks toward the hide key).
Don't read `obj.scale` / `obj.location` back after other kit calls: every `bpy.ops` call re-evaluates the animation at frame 1.
Use `k._scale(obj)` (rest scale, tracked by the kit) and keep your own positions in variables. Showing again: key the real scale with `ease="constant"`.
Swap objects at a cut by hiding and showing at the cut time. The viewer never sees the swap.

## Looks (style)
`look:` in script.yaml (default from `shortkit/style.py` DEFAULT_LOOK). Modules are in `blender/looks/`:
`toon` (cel shading + ink outlines) · `clay` (soft toy/clay) · `lowpoly` (faceted) · `neon` (dark, glowing, bloom).
Models never hardcode shading: they use color names, so every model works in every look.
`./sk looks N [t]` renders one frame in all looks side by side.

## Pacing checker (values in shortkit/style.py)
`finalize()` warns when > 2.5 s pass without a shot, pop, move etc., when a shot is shorter than 1.8 s
(too hectic) or longer than 4.5 s, and when world text is cut off by the frame.
`k.shot(..., flash=True)` marks a deliberate short insert (e.g. the hook flash-forward). Fix every warning.

## Debug a single frame
`./sk preview N` renders the 8 sheet frames at 540×960 (~1–2 min). Use `SK_VERBOSE=1 ./sk preview N` to see the Blender log.
