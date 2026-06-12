"""export — AssetIR → engine-neutral package → Aseprite / engine adapters (M3).

- ``sheet``   — sprite-sheet packer.
- ``aseprite``— Aseprite-format JSON (frames + frameTags + slices) + Lua import.
- ``neutral`` — one engine-neutral package; thin per-engine adapters come later.

Rule: never bake engine-specific assumptions into the core; the neutral package
is the contract, adapters are disposable (ARCHITECTURE_CRITIQUE.md §8). The M3
acceptance test is a round-trip: export → reopen in Aseprite → anchors intact.

DRAFT skeleton until M3 (needs M1 AssetIR + the locked DATA_CONTRACT.md).
"""
