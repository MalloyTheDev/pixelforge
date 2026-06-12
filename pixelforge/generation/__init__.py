"""generation — the Generator interface and its implementations.

The Generator is the ONLY part of the pipeline that ever *must* be a model
(ARCHITECTURE_CRITIQUE.md §2, §3). Everything behind the interface is swappable
without touching the pipeline:

- ``base``  — the :class:`Generator` interface (defined now; stable).
- ``stub``  — hand-made asset-library impl (V0.1 / M4).
- (later) ``static_model`` (V0.2), ``anim_model`` (V0.3+).

No model files and no PyTorch exist yet — by design.
"""

from pixelforge.generation.base import Generator

__all__ = ["Generator"]
