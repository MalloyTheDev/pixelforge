"""PixelForge — a pixel-art asset *compiler*.

The pipeline (see ``ARCHITECTURE_CRITIQUE.md``)::

    user text → Orchestrator/SpecAuthor → Spec → Generator → AssetIR
              → Validator → Repair → Exporter → Aseprite-ready package

The model is not the product. The data contract, validator, and exporter are.
This package is currently a **founding scaffold** (pre-M0): subpackages are
documented skeletons whose concrete data contract is intentionally deferred
until the M0 Aseprite spike produces real JSON. See
``docs/roadmap/M0-M1-checklist.md``.
"""

__version__ = "0.0.0"

__all__ = ["__version__"]
