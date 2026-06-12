"""Repair loop — violations → EditSpec → fix (M2).

DRAFT skeleton (ARCHITECTURE_CRITIQUE.md §9). Rules that keep it sane:
- Deterministic before generative (snap palette, clean alpha, recenter origin,
  pad canvas) — regenerate only when arithmetic cannot fix it.
- Repair and human edit emit the SAME EditSpec (§5 principle 3).
- Cap iterations (e.g. 3), log every attempt, escalate to a human if not converged.

TODO(M2): implement deterministic-only repairs first.
"""

from __future__ import annotations

MAX_REPAIR_ITERATIONS = 3
