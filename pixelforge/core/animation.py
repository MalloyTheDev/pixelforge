"""IndexedAnimation — frames sharing ONE palette, plus timing.

DRAFT skeleton (M1). Finalized against ``docs/DATA_CONTRACT.md`` (§4 timing,
§7 shared palette) after M0.

Design intent (ARCHITECTURE_CRITIQUE.md §5, §9, §11.7):
- ``frames``: list[IndexedSprite].
- HARD invariant: all frames share the same Palette and canvas; per-frame
  palettes are forbidden (prevents flicker / export breakage). Construction
  must raise on violation.
- ``name`` drawn from the controlled animation vocabulary (no free text).
- per-frame timing (ms, from Aseprite ``duration``), ``loop``,
  ``base_frame_index`` (identity anchor for the future animation model).

TODO(M1): implement once the contract is locked.
"""

from __future__ import annotations

# class IndexedAnimation: ...
