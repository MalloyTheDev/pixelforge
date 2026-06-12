"""IndexedSprite — a single sprite as ``uint8[H, W]`` indices + a Palette.

DRAFT skeleton (M1). Finalized against ``docs/DATA_CONTRACT.md`` (§2, §6 trim
policy) after M0.

Design intent (ARCHITECTURE_CRITIQUE.md §7, §11.9):
- ``indices``: NumPy ``uint8[H, W]`` where each value is a palette index.
- Invariant: every index < len(palette); shape == canvas.
- ``to_rgba()`` for export/eyeballing; ``from_indexed_png()`` loader (Pillow
  ``mode="P"``).
- ``silhouette()`` → boolean mask of non-transparent pixels (used by the
  validator and eval metrics later).

TODO(M1): implement once the contract is locked.
"""

from __future__ import annotations

# class IndexedSprite: ...
