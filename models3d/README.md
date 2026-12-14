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
| person | feet | color, skin, hair | cute character with face; pivots `arm_l`/`arm_r`, `head_pivot` |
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
| elephant | feet | color, ear, tusk | cute elephant facing -Y, ~1.6 tall; pivots `trunk_pivot`, `ear_l`/`ear_r`, `tail_pivot` |
| scale | base | w, d, color, dial | platform scale, dial faces -Y; pivot `needle` (rot local Z, negative = clockwise) |
| droplet | round center | r, color | teardrop water drop with highlight (rain, single drop) |
| wirecube | center bottom | w, d, h, thick, color | wireframe box to show a volume (1 m³, 1 km³) |

Rules for new generators: parts hang off **pivot empties** (never parent detail to a scaled mesh, it gets distorted);
2–3 palette colors; secondary detail; `k.pattern` for surfaces; check with `./sk models`.

## library/ (imported CC0 models: .glb/.gltf/.obj/.fbx/.blend)
Only CC0 sources: Kenney.nl, Quaternius, Poly Pizza (CC0 filter), Poly Haven. Low-poly works best.
Imported materials are auto-restyled to the nearest palette color. Record the source in `library/SOURCES.txt`.

## scenes/ (reusable sets: `build_set(k, origin, **params)`)
_none yet: promote a set here the second time you need it._
