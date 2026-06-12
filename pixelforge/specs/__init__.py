"""specs — the validated input contracts (the spine of the system).

- ``schemas/`` — JSON Schemas (the wire contract): ``sprite_spec.json``,
  ``anim_spec.json``, ``edit_spec.json``. Each carries ``spec_version``.
- ``models`` — typed pydantic objects + versioned ``load()``/validate.

Principles (ARCHITECTURE_CRITIQUE.md §5):
1. Separate HARD constraints (canvas, palette_limit, transparency) from SOFT
   hints (style tags, silhouette hint).
2. Version every spec from day one (``spec_version: "0.1"``).
3. Repair and user-edit share one ``EditSpec`` path.

DRAFT until M0 locks the data contract.
"""
