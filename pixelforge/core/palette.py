"""Palette — ordered RGBA entries and index maps.

DRAFT skeleton (M1). The concrete shape is finalized against the on-disk format
recorded in ``docs/DATA_CONTRACT.md`` (§2) after the M0 spike.

Design intent (ARCHITECTURE_CRITIQUE.md §6, §7):
- The *index array* is the source of truth, never RGB. The palette maps index
  → RGBA. This makes off-palette colors and anti-aliasing impossible by
  construction.
- Index 0 is reserved for transparency (confirm in the data contract).
- Perceptual (OKLab) merge for palette reduction is a M2/repair concern; only a
  typed stub belongs here.

TODO(M1): implement once DATA_CONTRACT.md §1/§2 are locked.
"""

from __future__ import annotations

# Intentionally no concrete implementation yet — see module docstring.
# class Palette: ...
