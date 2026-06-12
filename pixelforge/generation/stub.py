"""StubGenerator — the V0.1 / M4 hand-made-asset-library generator.

DRAFT skeleton. Implemented at M4 (after M0 produces the seed assets and M1/M3
land the AssetIR + exporter). It satisfies the :class:`Generator` interface by
looking up a matching hand-made asset from ``assets/`` instead of generating one.
This lets the full pipeline run end-to-end with **no trained model** — the most
important milestone (ARCHITECTURE_CRITIQUE.md §10, end of M4).

TODO(M4): implement library lookup keyed by spec identity.
"""

from __future__ import annotations

from pixelforge.generation.base import AssetIR, Generator, Spec


class StubGenerator(Generator):
    """Hand-made asset library backend (not yet implemented — M4)."""

    def generate(self, spec: Spec, base: AssetIR | None = None) -> AssetIR:
        raise NotImplementedError(
            "StubGenerator is implemented in M4, after M0 seed assets and the "
            "M1 AssetIR / M3 exporter exist. See docs/roadmap/M0-M1-checklist.md."
        )
