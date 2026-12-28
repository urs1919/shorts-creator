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
| `k.part(model_root, "leg_fl")` | a model's named pivot/part (names in models3d/README.md), safe with several copies of a model. Animate pivots with `k.key(..., rot=)` and absolute values: `turn`/`move` read the current pose, which is unreliable once keys exist |
| `k.mesh(verts, faces, color, loc)` | custom geometry |
| `k.glow(color, strength)` / `k.flat(color)` | emissive / unlit materials (`obj.data.materials.append(...)`) |
| `k.glass(color="sky", alpha=0.3)` | see-through look-shaded material (canopies, windows, jars): `k.add(..., color=k.glass(), finish=False)` |
Colors: red orange yellow green teal blue purple pink white paper grey ink skin brown sky space (or hex).
Origins: generators document where their origin is (e.g. `tower` = base → `grow` makes it taller).

## Camera (the most important part for retention)
- `k.shot(t, pos, look_at, lens=35, drift=(0,0,0), aim_drift=(0,0,0), lens_end=None, ease="sine", cut="cut"|"whip", flash=False)`: hard cuts are silent, whips whoosh
  A new shot at time t holds until the next one. **The camera always moves**: drift moves the camera and aim_drift moves the target over the shot. lens_end defaults to a slow 6% push-in.
  `cut="whip"` = fast whip-pan into this shot (whoosh sfx).
- `k.shake(t, strength=0.25, dur=0.4)` impact shake.
- Lens guide: 18–24 dramatic wide / low angle, 35 normal, 50–75 close-up/macro.

## Motion verbs (each adds a matching sfx and counts as a pacing "event")
| verb | effect |
|---|---|
| `k.pop(obj, t)` | hidden → scale in with overshoot |
| `k.slam(obj, t, shake=0.15)` | 3× → 1× in 0.2 s + thud + shake (objects, reveals; words: `k.title`) |
| `k.drop(obj, t, height=4)` | falls in and bounces |
| `k.move(obj, t0, t1, to=/by=, ease)` | translate |
| `k.turn(obj, t0, t1, to=/by=(deg))` · `k.spin(obj, t0, t1, axis, turns)` | rotate |
| `k.grow(obj, t0, t1, to)` | scale (riser sfx) |
| `k.squash(obj, t)` | jelly squash on impact |
| `k.vanish(obj, t)` | shrink away |
| `k.bob(obj, t0, t1, amp)` | idle float |
| `k.burst(t, loc, n, colors, radius)` | confetti/debris burst |
| `k.ripple(t, loc, radius=6, color="yellow", dur=1.6, width=0.08)` | glowing ring expands flat on the ground from loc, then sinks away (sound/seismic waves, impacts). Fire a few 0.4–0.7 s apart for a wave train |
| `k.key(obj, t, loc=, rot=, scale=, ease=)` | raw keyframe. ease: out in inout pop bounce elastic expo linear constant sine |
| `k.sfx(name, t, db)` | extra sound: pop tick click whoosh swish thud ding correct wrong scribble paper riser thunder zap |
Hiding: `k.key(obj, t, scale=1e-4, ease="constant")` (key the visible scale 1 frame earlier, else it shrinks toward the hide key).
Don't read `obj.scale` / `obj.location` back after other kit calls: every `bpy.ops` call re-evaluates the animation at frame 1.
Use `k._scale(obj)` (rest scale, tracked by the kit) and keep your own positions in variables. Showing again: key the real scale with `ease="constant"`.
Swap objects at a cut by hiding and showing at the cut time. The viewer never sees the swap.

## Acting (`hero` character)
```python
from actor import Actor, geo                      # at the top of scene.py
a = Actor(k, loc=(0, 0, 0), size=1.0, rot=(0, 0, 0), parent=None)   # a.r = model root (move/turn it), a.p = pivots
a.pose(0.0, arm_l=(0, 60, 0), arm_r=(0, -60, 0), look=(0.02, 0.01), brow=0.04, tilt=10, mouth=0.8)   # mouth 0 = smile, > 0 = gasp
a.pose(1.2, mouth=0, point=True); a.blink(0.8, 2.1); a.hold(t_cut)  # hold = keep the last pose until a cut
```
`geo(lon, lat, r)` = position of a place on the `earthmap` model.

## Crowds, physics, effects
| call | effect |
|---|---|
| `k.join(root)` → obj | merge a static model (text included) into ONE mesh (pivots are gone); do this before cloning |
| `k.clone(obj, loc, size, rot, parent)` | linked copy, hundreds cost almost nothing (crowds, trees, towers) |
| `k.bake(obj, t0, t1, fn, step=1, hide_before=, hide_after=)` | `fn(t) -> (loc, rot_deg, scale)` (each may be None): vortices, springs, orbits. `step=2` for crowds. Holds the last value. In loops bind variables as defaults (`def fn(t, a=a)`) |
| `k.fly(obj, t0, t1, vel, spin, gravity, floor, bounce, rest, loc=)` | ballistic physics with bounces. Let t1 run past the landing, else it freezes in the air |
| `k.firework(t, loc, radius, color, n=70, dur=1.7, rocket=0)` | firework shell bursting at t (one mesh, cheap); rocket = height of the rising spark; t < 0 = already open at frame 0 |
| `k.bolt(p0, p1, t0, t1, r=0.06, color, branches=5, jag=0.09, variants=3, energy=3000, seed, grow, flick)` | lightning or spark from p0 to p1: jagged white core + colored halo + branches, flickers between `variants` shapes, lights the set (`energy` watts, 0 = no lamp), thunder/zap sfx |
| `k.dissolve(root, t0, t1, z0, z1, keep="below"\|"above", edge="sky")` | glowing scan line hides/reveals by world height; use both on two objects to transform one into the other |
| `k.points(joined_obj, n, size, color)` | glowing point-cloud ghost of a mesh |
| `k.tube(pts, r, color, parent, smooth=0)` | tube through points, r may be a list (taper), smooth = rounded curve |
Crowds: set `obj.visible_shadow = False`, otherwise their shadows clutter the subject.
Vortex/loop trick: use a period of `k.duration / n`, then the last frame flows into the first.
`k.stage(kind="sky", color, horizon="#FF7E5F")` = gradient sky. Space stages scatter stars up to 380 units: keep other sets ≥ 600 away.

## Underwater (`from water import Water`)
Cheap depth haze (every material fades to the water color with distance), no volumetrics. No `k.stage` needed; keep sets ~500 apart.
```python
w = Water(k)                                             # first
w.mood(t, up, mid, down, near, far, sun=2, sun_color="#D8F4FF", rim=1, world=0.4, ease="constant")   # at every set change; "linear" fades to the next mood
w.surface(o)                                             # water surface seen from below
w.rays(o, n, length, spread, y=(3, 12), strength=0.2, t0, t1)   # sun shafts (list, hide them at the cut)
w.bubbles(lambda t: pos, t0, t1, n, spread, size)        # bubble trail; w.specks(o, n, box, t0, t1) = marine snow
w.light("SPOT"|"POINT", color, [(t, watt, "constant")], loc, parent, shadow=)     # lamp with keyed energy
w.additive(name, color, strength)                        # see-through light material (lamp beams)
w.finish()                                               # LAST line of build()
```
For big sets that need no haze use near=200, far=900. `far` must stay below 1500 (radius of the backdrop dome), else the backdrop turns white.
Works for any thick atmosphere, not only water (e.g. planet clouds, space with near=750, far=1300 and `w.specks(vel=(0,0,0))` as stars).
An `ease="linear"` mood fades until the NEXT mood: to hold it, repeat it one frame before the next cut.
Endless fall: keep the figure in frame and `k.bake` clones upwards with `(phase + speed * t) % H`. `Actor(k, model="diver")` = the hero with a diving helmet.

## Looks (style)
`look:` in script.yaml (default from `shortkit/style.py` DEFAULT_LOOK = `studio`, the channel style: keep it). Modules are in `blender/looks/`:
`studio` (soft-lit designer toy, bloom, no outlines; the default) · `toon` (cel shading + ink outlines) · `clay` (soft toy/clay) · `lowpoly` (faceted) · `neon` (dark, glowing, bloom).
Models never hardcode shading: they use color names, so every model works in every look.
`./sk looks N [t]` renders one frame in all looks side by side.

## Pacing checker (values in shortkit/style.py)
`finalize()` warns when > 2.5 s pass without a shot, pop, move etc., when a shot is shorter than 1.8 s
(too hectic) or longer than 4.5 s, and when world text is cut off by the frame.
`k.shot(..., flash=True)` marks a deliberate short insert (e.g. the hook flash-forward). Fix every warning.

Poses blend toward the NEXT key, even across a cut: repeat the last pose one frame before the cut (`Actor.hold(t)`).

## Debug a single frame
`./sk preview N` renders the 10 sheet frames at 540×960 (~1–2 min). Use `SK_VERBOSE=1 ./sk preview N` to see the Blender log.

Constant (`window`-style) scale keys at the same frame as a later `k.bake` on the same object get overwritten: bake first, then window.
Light mood per set: key `k.sun.data`, the `rim` light and the world strength with constant keys at the cuts.
`hide_before=True` on a LATER bake of the same object also hides frame 0: leave it out if the object is visible at the start (loop shots).
Don't call `k._scale()`/`window` after a bake that animates scale or hides: it reads the hidden scale. Use `hide_before`/`hide_after` instead.
