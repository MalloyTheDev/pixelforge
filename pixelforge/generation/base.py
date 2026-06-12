"""The Generator interface.

This interface is defined *now* (it is a doctrine-level commitment, not a guess
about the data contract): V0.1 ships a stub backed by a hand-made asset library;
V0.2 swaps in a model behind the *same* interface without touching the pipeline
(ARCHITECTURE_CRITIQUE.md §2 "two architectural rules that matter most").

Types are intentionally loose (``Any``) until M1 finalizes ``Spec`` and
``AssetIR`` against the locked data contract. Tighten the annotations in M1
once ``pixelforge.specs.models`` and ``pixelforge.core.asset`` exist.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

# TODO(M1): replace `Any` with `AssetIR` / `SpriteSpec | AnimSpec` once defined.
Spec = Any
AssetIR = Any


class Generator(ABC):
    """Turn a validated spec (plus an optional base identity) into an AssetIR.

    Contract:
        generate(spec, base=None) -> AssetIR

    The ``base`` argument carries an existing identity for animation/edit
    generators (image-to-image lineage); static generators ignore it. Keeping it
    in the signature from day one means the animation path (V0.3+) does not force
    an interface change.

    Implementations:
        - StubGenerator (V0.1): pulls from the M0 hand-made asset library.
        - StaticModelGenerator (V0.2): palette-index model.
        - AnimationGenerator (V0.3+): conditioned on ``base``.
    """

    @abstractmethod
    def generate(self, spec: Spec, base: AssetIR | None = None) -> AssetIR:
        """Produce an AssetIR for ``spec``. Pure w.r.t. ``spec.seed`` if present."""
        raise NotImplementedError
