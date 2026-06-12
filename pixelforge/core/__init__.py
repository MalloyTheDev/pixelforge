"""core — the canonical in-memory truth (AssetIR).

Modules (M1, designed *around* the locked ``docs/DATA_CONTRACT.md``):

- ``palette``   — :class:`Palette`: ordered RGBA entries, index maps, quantize.
- ``sprite``    — :class:`IndexedSprite`: ``uint8[H, W]`` + a :class:`Palette`.
- ``animation`` — :class:`IndexedAnimation`: frames + ONE shared palette + timing.
- ``asset``     — :class:`AssetIR`/:class:`IndexedAsset`: sprite(s) + anchors + meta.

These are DRAFT skeletons until M0 locks the data contract. Do not finalize
field definitions before then (doctrine: reality first).
"""
