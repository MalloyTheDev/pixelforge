"""AssetIR / IndexedAsset — the canonical internal truth format.

DRAFT skeleton (M1). Finalized against ``docs/DATA_CONTRACT.md`` (§5 anchors,
§8 provenance) after M0.

Design intent (ARCHITECTURE_CRITIQUE.md §2, §6, §8, §11.8):
- The one object every pipeline stage passes around: Generator produces it,
  Validator checks it, Repair edits it, Exporter serializes it.
- Fields: ``asset_id``, ``asset_type``, base ``IndexedSprite``, optional
  ``IndexedAnimation``s, ``anchors`` (origin/pivot in px AND normalized;
  hitbox/hurtbox as ``[x, y, w, h]``), shared ``Palette``, ``provenance``
  (source/license/author — mandatory from record #1), free ``metadata``.

TODO(M1): implement once the contract is locked.
"""

from __future__ import annotations

# class AssetIR: ...
# IndexedAsset = AssetIR
