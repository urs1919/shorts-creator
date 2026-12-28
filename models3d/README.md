# 3D model library (reuse = consistent style + fewer tokens)

All models use palette color NAMES, never materials, so they restyle automatically with the active look.
Call with `k.model(name, loc=, size=, rot=, color=, **params)`.

## generators/ (procedural, `make(k, **params)` returns root object)
| name | origin | params | notes |
|---|---|---|---|
| paper | center bottom | w, d, thick, lines | A4 sheet, ruled lines |
| tower | **base** | w, d, h, layers, stripe | stack of sheets/layers → `k.grow(obj,t0,t1,(1,1,N))` |
| phone | base | color, screen, apps | ~1.5 tall upright, screen + app grid faces -Y, notch, camera bump |
| building | base | h, w, windows, seed | skyscraper: window bands, ledges, entrance, crown, antenna |
| house | base | w, d, h, color, roof | gable roof, door, windows, chimney; front -Y |
| person | feet | color, skin, hair | simple background figure (main character: `hero`); pivots `arm_l`/`arm_r`, `head_pivot` |
| car | base | color, l | cartoon car facing +X |
| tree | base | h, color, trunk, seed | trunk + 3 foliage blobs |
| mountain | base | h, r, color, snow | faceted peak with snow cap |
| cloud | center | size, seed | puffy sphere cluster |
| globe | center | radius, land, clouds, atmosphere, seed | Earth: pattern continents, ice caps, clouds, glow shell |
| moon | center | radius, dark, seed | mottled maria + raised craters (facing -Y) |
| sun | center | radius, rays | emissive, glows in every look |
| rocket | base | color, accent, h, flame | nose up, porthole, fins, glowing flame |
| arrow | tail | length, width | points +X |
| coin | center | radius, symbol | lies flat, embossed rim + € |
| elephant | feet | color, ear, tusk | cute elephant facing -Y, ~1.6 tall; pivots `head`, `trunk_pivot`, `ear_l`/`ear_r`, `tail_pivot`, legs `leg_fl/fr/bl/br` (hip, z=0.62) |
| scale | base | w, d, color, dial | platform scale, dial faces -Y; pivot `needle` (rot local Z, negative = clockwise) |
| droplet | round center | r, color | teardrop water drop with highlight (rain, single drop) |
| wirecube | center bottom | w, d, h, thick, color | wireframe box to show a volume (1 m³, 1 km³) |
| acacia | base | h, color, trunk, seed | savanna tree: leaning trunk, 3 branches, wide flat umbrella canopy |
| soilcut | top center (z=0 = ground) | w, d, depth, seed, tufts, color | ground cross-section diorama: grass, soil/clay/rock layers, stones + roots on the cut face (-Y) |
| footcut | sole center | color, flesh, pad, bone, sensor | elephant foot cutaway (cut face -Y, toes -X): tiptoe bones, fat cushion, onion sensors; pivots `sensor_0..7`, `bone_top` |
| jet | fuselage center | color, accent, flame, gear | generic fighter (no markings), nose +X, ~11 long; see-through canopy; pivots `canopy` (rear hinge, rot Y − = open), `flame` (afterburner), `seat` (mount at SEAT=(2.45,0,−0.18)); gear=True → ground at z=−1.7 |
| ejectseat | bottom of rocket pack | color, cushion, accent, flame | faces +X, ~1.6 tall: rails, catapult tube, headbox, hazard firing handle; pilot sits at PILOT=(0.06,0,0.36); pivots `flame`, `vernier`/`vernier_flame` (hidden flames: key scale), `gyro` (spin local Y), `drogue`, `catapult`, `handle` |
| pilot | under seat bone | color, helmet, accent, visor | seated jet pilot facing +X: helmet, visor, mask, vest; pivots `head`, `arm_l/r` (hang down; rot Y −90 = forward, 165 = up), `leg_l/r`, `knee_l/r`, `garter_l/r` |
| prism | stand bottom center | w, h, d, stand, edge | glass triangular prism (cross-section in X-Z, apex up at z=0.12+h) with glowing edges; light enters from -X |
| molecule | center | r, color, accent, gap | air molecule (O2/N2): two glossy fused atoms along X with highlights |
| eye | eyeball center | r, iris, lid | big cartoon eyeball looking -Y: striped iris, pupil, veins; pivots `iris` (look around), `pupil`, `lid` (rot X −70 open, 90 closed = blink) |
| parachute | harness point (bottom) | r, h, color, accent, gores, lines | striped round canopy + lines; pivot `canopy`; r≈0.5 works as a drogue chute |
| hero | feet | color, skin, hair, pants, shoes | expressive main character ~1.95 tall, facing -Y; pivots `head`, `brow_l/r`, `pupil_l/r`, `lid_l/r` (scale 1 = closed), `smile`/`gasp` (swap by scale), `arm_l/r`, `fore_l/r`, `finger_r` (scale 1 = pointing), `leg_l/r`. Use the `Actor` helper (docs/kit-api.md) |
| minifig | center | color, skin, hair | tiny person, 1 tall, one mesh → `k.clone` for crowds |
| sugarcube | center | color, glow, grains | edge length 1, pressed crystals, optional glowing specks |
| coffeecup | saucer base | color, saucer | mug with coffee, handle, saucer |
| breaktable | floor center | w, d, h, n, hit | table pre-cut into shards: pivots `shard_0..N` (`root["shards"]`), `tleg_0..3` → `k.fly` them |
| stadium | pitch center | crowd | football stadium ~20×16, one mesh (cloneable, also as giant backdrop) |
| eiffel | base center | color, accent | Eiffel Tower, 1 tall, one mesh |
| balance | floor center | color, h, arm, drop, pan | two-pan balance; pivots `beam`, `pan_l/r` (hang points) |
| earthcut | center | radius, seed | Earth cut in half toward -Y: crust, mantle, glowing core |
| sheep | feet | color, face | fluffy sheep facing -Y; pivots `head`, `jaw`, `ear_l/r`, `pupil_l/r` |
| astronaut | feet | color, accent, skin, hair | `hero` in a spacesuit (all hero pivots work) plus `helmet`, `pack` (chest box), `tear` (rip on left upper arm, local -X = outward), `cheek_l/r` (scale 1 = puffed) |
| lungs | center | color, vein | cartoon lungs + windpipe; pivots `lobe_l/r` (scale = breathe), `cracks_l/r` (glowing, hidden) |
| mouth | center | skin, lips | wide open mouth from the front, ~5 wide; pivots `tongue`, `uvula` |
| satellite | center | color, panel | gold box, dish, two solar wings along X, ~6 wide |
| vacchamber | floor center | color, accent | vacuum test chamber open toward -Y; pivots `door` (rot Z), `glare`, `lamp_0..3` |
| bee | feet | color, stripe, wings, lite | cute honeybee facing -Y, ~1.1 long; pivots `head`, `wing_l/r` (rot Y = flap), `pupil_l/r`, `lid_l/r`, `smile`/`gasp`, `abdomen`; `lite=True` + `k.join` → `k.clone` swarms |
| hornet | body center | color, dark, lite | giant hornet facing -Y, ~3 long, feet at z=-0.95; pivots `head`, `wing_l/r`, `jaw_l/r` (rot Z), `pupil_l/r`, `lid_l/r`, `brow_l/r`, `abdomen`, `legs` |
| hive | entrance floor, front wall | color, roof, board | hollow Japanese box hive for bee-scale sets, 11 wide, ~12 tall, entrance 6×4 facing -Y, honeycomb inside, landing board to y=-7; `k.join` + size 0.1 = garden scale |
| thermometer | base | marks | ~9.6 tall, two shelves on the right for characters; pivot `column` (scale z 0..1) |
| moonscape | **sphere center** (top at z=radius) | color, dark, radius, half, na, nb, craters, rmin, rmax, seed | Moon with real crater relief, one mesh; spin around X = endless low flight along +Y (scatter rocks with `k.clone`); half=90, radius≈6 = whole Moon |
| apollo | mid-body | color, accent, window | 1960s Moon capsule without markings, nose +X, ~4.9 long; main window at local +Z (roll = rot X); static, `k.join` it |
| airliner | fuselage center | color, accent, belly, gear, night | generic twin-jet without markings, nose +X, ~12 long and wide; gear=True → ground at z=−1.9; pivots `fan_l/r`; `k.join` it for flights and clones |
| earthmap | center | radius, color, land, ice, atmosphere | Earth with the REAL simplified continents (raised); lon 0 faces -Y, turn longitude L to the camera with rot z = −L; position of a place: `geo()` (docs/kit-api.md) |
| palm | base | h, color, trunk, seed | palm tree with ringed trunk, arched fronds, coconuts |
| calendar | center bottom | month, day, year, color, block | tear-off calendar facing -Y, 2 × 2.4; block=False = one loose sheet for flying pages |
| rowboat | waterline center | color, trim, wood | rowing boat ~3.2 long, bow +X; figure's feet at z=−0.12 |
| partyhat | rim center | color, stripe, pom | striped party hat; on `hero`: parent to pivot `head` at (0, 0.03, 0.72), size 1.15 |
| hand | palm center | color, crease, cuff | open left hand, palm up, fingers +Y, units = cm (~19 long), real skin-ridge spacing via shader; `palm` child is the mesh (ray_cast for the ground), `root["tips"]` = flat xyz list of fingertip pads |
| hairshaft | base | color, edge, r, h, bend, step, seed | one microscopic hair with overlapping cuticle scales; `k.join` + `k.clone` = forest |
| bloodcell | center | color, kind | true biconcave red cell, diameter 1, flat in XY; kind='white' = bumpy white cell (size ~1.7) |
| bacterium | center | color, dna, flagella | see-through rod 2.3 × 1 (nose +X), DNA + ribosomes inside; pivots `body`, `flag_0..4` (spin rot X) |
| virus | center | color, spike, spikes, seed | coronavirus to scale, envelope radius 1 (= 46 nm), 25 spike trimers; static, `k.join` |
| dna | center | turns, backbone, sugar, seq_seed | B-DNA ball model, units = nm, axis Z, 10.5 pairs/turn, right-handed, major/minor groove; `k.join` |
| atom | center | n, seed, core | carbon atom as electron cloud, radius ~1; pivots `cloud_0..2`, `nucleus` (scale = size) |
| sedan | ground center | color, roof (metal/soft), soft, cage | chunky car with a real cabin, nose +X, ~5 × 2.4 × 2.4; driver = `hero` size 0.85 at (−0.2, 0.46, 0.5), rot z 90, legs rot X −88, parented to the car (passenger y −0.47); pivots `wheel_fl/fr/bl/br`, `tire_*`, `hoop_0..15` (glowing shell rings, hidden: scale 1); helpers `station(x)`, `rail_at(x)` give the surface |
| faradaycube | floor center | a, n, wood, wire | walk-in wire cube of 1836, 4.1 edge, on glass feet, inside floor z=0.56 |
| sparkmachine | floor center | brass, wood | 1830s plate electrical machine, brass ball at (2.35, 0, 2.0); pivot `plate` (spin rot Y) |
| xmastree | base | color, h, seed | Christmas tree in a pot with baubles; pivots `lights_a/b`, `star` |
| diver | feet | color, brass, tank | `hero` with glass bubble helmet, brass collar, air tank and helmet lamp (`Actor(k, model="diver")`), ~2.3 tall; pivots `helmet`, `lamp` (shines along local -Y) |
| anglerfish | body center | color, belly, light | funny-scary anglerfish facing -Y, ~3.4 wide; pivots `jaw` (rot X, + = open, ~35), `lure`, `bulb` (glowing tip: parent a lamp with shadow off), `tail` (rot Z), `fin_l/r` (rot Y), `pupil_l/r` |
| shipbow | ground under the stem | color, rust, deck, seed | rusty bow of a 1912 liner without markings, pointing -Y, 11 wide, 15 tall, 34 long; static, `k.join` it |
| amphipod | feet | color, shell, lite | cute deep-sea amphipod facing -Y, ~1.6 long; pivots `head`, `pupil_l/r`, `ant_l/r`, `arm_l/r`; `lite=True` + `k.join` → crowds |
| fish | center | color, stripe, fin | small reef fish facing -Y, ~1.2 long; pivot `tail`; `k.join` + `k.clone` = school |
| spermwhale | body center | color, belly | sperm whale, nose -Y, ~16 long; pivots `tail` (rot X), `jaw` (rot X), `fin_l/r` |
| jellyfish | bell rim center | color, core, arms | glowing jellyfish, radius 1, tentacles 3 long; `k.join`, then bake the scale (x, y wide / z flat) = pulse |
| coral | base | color, kind (branch/tube/fan), seed | coral cluster ~1.2 tall; `k.join` + `k.clone`, `k.orient` it on walls |
| ricegrain | center | color, sides, rings | polished rice grain, length 1 along X; helper `scatter(places)` merges thousands of grains into one mesh |
| riceheap | base center | r, h, grain, n, color, base, seed | heap with real grains on the surface, one mesh (scale = grow, `k.clone`); helper `height(d, r, h)` = surface height for half-buried figures; big heaps need n≈14000 |
| chessboard | floor center | sq, h, dark, light, frame, trim, base | board on a carved block, surface at z=h; helper `square(i, sq, h)` = center of field 1–64 (1 = front left) |
| king | feet | color, hair, gold | `hero` with robe, fur collar, beard and crown (`Actor(k, model="king")`), ~2.3 tall; extra pivot `crown` (rest loc (0, 0.03, 0.74)) |
| throne | floor center | color, gold, wood | golden throne facing -Y, seat z=0.66 (seated king: root +0.12, legs rot X −88); one mesh |
| brandenburggate | ground center | color, shade, green | Brandenburg Gate with quadriga, 10 wide, ~5.2 tall; one mesh |
| jupiter | center | radius, window, cut, face, storm, res | Jupiter with computed swirling bands + Great Red Spot (lat −22, lon 0 faces -Y; rot x −22 brings it to the front); `window=(lon0, lon1, lat0, lat1)` = sharp close-up patch; `storm=True` = spot that turns (key material `jupiter_storm`, node `storm_rot`); `cut=42` = wedge open, inside with smooth layers, pivot `core`; `face=True` = hidden pivots `eye_l/r`, `lid_l/r`, `smile` (scale 1 = visible) |
| galileoprobe | body center | color, shell | golden 1990s Jupiter probe, ~2 wide; pivots `lamp`, `dish`; hang it on `parachute` (r=2, h=2.7) at z=1.25 |
| stormcloud | base center | color, h, r, n, flat, seed | towering billowy cloud, one mesh → `k.clone` for cloud canyons |

Rules for new generators: parts hang off **pivot empties** (never parent detail to a scaled mesh, it gets distorted);
2–3 palette colors; secondary detail; `k.pattern` for surfaces; check with `./sk models`.

## library/ (imported CC0 models: .glb/.gltf/.obj/.fbx/.blend)
Only CC0 sources: Kenney.nl, Quaternius, Poly Pizza (CC0 filter), Poly Haven. Low-poly works best.
Imported materials are auto-restyled to the nearest palette color. Record the source in `library/SOURCES.txt`.

## scenes/ (reusable sets: `build_set(k, origin, **params)`)
_none yet: promote a set here the second time you need it._
