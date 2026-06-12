"""Typed spec models — SpriteSpec / AnimSpec / EditSpec.

DRAFT skeleton (M1). The fields mirror ARCHITECTURE_CRITIQUE.md §5 and are
validated against the JSON Schemas in ``specs/schemas/``.

Plan (M1.6):
- pydantic models for the three specs.
- ``load(path | dict) -> Spec`` that (a) validates against the JSON Schema and
  (b) parses into the typed model. Schema = wire contract; pydantic = ergonomics.
- versioned dispatch on ``spec_version``; unknown version → clear error.

The controlled animation vocabulary (idle/walk/jump/hurt/death/cast/open/close/
spin/glow/flame/blink) is defined once and referenced by both schema and model.

TODO(M1): implement once schemas exist and DATA_CONTRACT.md is locked.
"""

from __future__ import annotations

SPEC_VERSION = "0.1"

# Controlled animation vocabulary — confirm/trim against DATA_CONTRACT.md §4.
ANIMATION_VOCABULARY: tuple[str, ...] = (
    "idle", "walk", "jump", "hurt", "death", "cast",
    "open", "close", "spin", "glow", "flame", "blink",
)

# class SpriteSpec(BaseModel): ...
# class AnimSpec(BaseModel): ...
# class EditSpec(BaseModel): ...
