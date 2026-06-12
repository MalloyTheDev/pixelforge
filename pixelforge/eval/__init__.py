"""eval — task-specific, deterministic metrics (built early, on purpose).

FID is a weak metric for pixel art (ARCHITECTURE_CRITIQUE.md §7). Build
deterministic, task-specific metrics instead. The human-eval grid harness
(``human.py``) is deferred to V0.2.

DRAFT skeleton; the metrics that only need ``core`` (palette adherence,
silhouette IoU, origin stability, transparency cleanliness) can land as early
as M1/M2 once AssetIR exists.
"""
