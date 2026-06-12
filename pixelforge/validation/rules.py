"""Validator rule registry — deterministic game-readiness checks (M2).

DRAFT skeleton. Each rule returns a structured violation, not a boolean
(ARCHITECTURE_CRITIQUE.md §9). Planned rules:

- canvas size matches spec
- palette ≤ limit; every pixel maps to a valid index; ONE shared palette/anim
- transparency: binary alpha only (no fractional alpha, no AA halos)
- no blur / no anti-aliasing
- frame integrity: all frames same canvas; count matches spec
- anchor sanity: origin/pivot inside canvas; hitbox/hurtbox inside + non-zero
- drift: consecutive-frame silhouette IoU within bounds; shift ≤ budget
- metadata validates against JSON Schema

TODO(M2): implement after M1 lands AssetIR + specs.
"""

from __future__ import annotations

# Violation = {"rule": str, "severity": str, "detail": str, "suggested_op": ...}
