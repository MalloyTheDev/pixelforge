"""Aseprite exporter (M3).

DRAFT skeleton. Emits Aseprite-format ``--data`` JSON (frames + frameTags +
slices for origin/hitbox/hurtbox) and a Lua import script that rebuilds
layers/tags/slices. Modeled on the *real* export captured in M0
(``assets/m0_exports/``) and the rules in DATA_CONTRACT.md §3–§6.

TODO(M3).
"""

from __future__ import annotations
