"""Look presets. Each module provides:
  setup(k)                         render/world/light settings
  shade(k, nt, col, kind)          -> shader output socket, from a COLOR SOCKET (kind: obj | backdrop)
  finish(k, obj, kind, size)       per-object modifiers (outline, bevel, flat shading)
  DETAIL dict, optional DOME_DIM
Materials are built by kit.py (solid color or patterns) and handed to shade(), so every
pattern/material works in every look."""
