"""Deterministic pixel-art metrics.

DRAFT skeleton (ARCHITECTURE_CRITIQUE.md §7). Planned, all arithmetic:

- ``palette_adherence`` — fraction of pixels on the declared palette (1.0 by
  construction in index space; meaningful when checking imported RGB).
- ``silhouette_iou`` — IoU of non-transparent masks between consecutive frames
  (the anti-drift signal).
- ``origin_stability`` — max origin shift across frames (1px wobble = in-engine
  vibration).
- ``transparency_cleanliness`` — fraction of fractional-alpha / AA-halo pixels.

These depend only on ``core``, so they can land alongside M1/M2.
TODO(M1/M2): implement once AssetIR exists.
"""

from __future__ import annotations
