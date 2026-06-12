"""Engine-neutral package (M3).

DRAFT skeleton. Emits: atlas PNG + per-frame UV rects + animation clips
(name → frame indices + per-frame ms + loop) + origin (px and normalized) +
collision shapes + ``pixels_per_unit``. Per-engine adapters (Godot/Unity) are
thin and disposable and arrive later (ARCHITECTURE_CRITIQUE.md §8).

TODO(M3).
"""

from __future__ import annotations
