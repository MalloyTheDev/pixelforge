# M0 → M1 Implementation Checklist

The concrete, ordered, do-this-next checklist that turns
[`ARCHITECTURE_CRITIQUE.md`](../../ARCHITECTURE_CRITIQUE.md) into work.

**Doctrine (do not violate):** Data-contract first → AssetIR first → Validator
first → Exporter first → Dataset first → **Model second.** *Data is the project.*
**Reality before code:** M1 code is designed *around* the real Aseprite JSON that
M0 produces — not before it.

Legend: `[ ]` todo · `[~]` in progress · `[x]` done · 🧍 = human/GUI task
(cannot be automated in CI) · 🤖 = code task.

---

## M0 — Empirical spike (days, not weeks)

> **Goal:** produce *real* Aseprite exports and let reality dictate the data
> contract. **No PyTorch. No models. No clever code.** The deliverable is a real
> JSON file + a written contract decision.
>
> **Runbook with exact commands:** [`docs/m0/README.md`](../m0/README.md).

### M0.1 — Author the seed assets in Aseprite  🧍
- [ ] Decide and freeze the **one** canvas size for the spike (recommend `32×32`).
- [ ] Hand-make **5 simple items** (e.g. `sword`, `potion`, `key`, `coin`, `shield`).
      One palette each, ≤ 8 colors, binary alpha, outlined, no anti-aliasing.
- [ ] Hand-make **one 4-frame slime idle** animation (squash/stretch), **one
      shared palette across all 4 frames**.
- [ ] Save source `.aseprite` files into `assets/seed/` (these are tracked design
      artifacts — they are the ground truth for the M3 round-trip test).

### M0.2 — Add game metadata by hand in Aseprite  🧍
- [ ] Add a **frame tag** named `idle` (from → to, direction, repeat) on the slime.
- [ ] Add an **`origin` slice** with a **pivot** (the feet/anchor point).
- [ ] Add **`hitbox`** and **`hurtbox`** slices (rects) — use slice **user data**
      to carry their role/type.
- [ ] Confirm anchors are consistent across all 4 slime frames (origin must not
      wobble — a 1px wobble = in-engine vibration).

### M0.3 — Export from the Aseprite CLI  🧍
- [ ] Export the slime: sheet PNG + `--data` JSON + `--list-tags` + `--list-slices`
      (see runbook for the exact one-liner).
- [ ] Export the 5 items (individually or packed).
- [ ] Save **every** raw export under `assets/m0_exports/` **unedited**. Do not
      hand-fix the JSON — we want what Aseprite *actually* emits.
- [ ] Capture the Aseprite version string (`aseprite --version`) into the runbook
      notes (the JSON `meta.app`/`meta.version` should match).

### M0.4 — Read the real JSON and lock the contract  🧍🤖
- [ ] Open the exported JSON and read it field by field. Note especially:
  - [ ] `frames` — keys, `frame` rect (`x,y,w,h`), `spriteSourceSize`,
        `sourceSize`, `duration`, `rotated`, `trimmed`.
  - [ ] `meta.frameTags` — `name`, `from`, `to`, `direction`, `repeat`.
  - [ ] `meta.slices` — `name`, `color`, `data` (user data), `keys[]` with
        `bounds`, `pivot`, `center` (9-slice).
  - [ ] `meta.size`, `meta.scale`, `meta.format`, `meta.layers` (if exported).
  - [ ] How **trim** interacts with anchors (trimmed frames shift the origin —
        decide: export untrimmed, or store the trim offset).
- [ ] **Write [`docs/DATA_CONTRACT.md`](../DATA_CONTRACT.md)** — fill in every
      TODO from the *observed* JSON. This is the single source of truth M1 builds
      against. Record decisions: trim policy, origin source (slice pivot),
      hitbox/hurtbox encoding (named slices + user data), shared-palette rule,
      timing source (`duration` ms vs fps).

### M0 — Definition of done
- [ ] `assets/seed/*.aseprite` committed.
- [ ] `assets/m0_exports/*.{png,json}` committed (raw, unedited).
- [ ] `docs/DATA_CONTRACT.md` written and free of TODOs, citing the real export.
- [ ] A one-paragraph "what surprised me about Aseprite's output" note in the
      contract doc.

**Gate:** Do not start M1 code until `DATA_CONTRACT.md` is locked. M1 types mirror
the contract; the contract mirrors reality.

---

## M1 — Data model + specs

> **Goal:** the canonical in-memory truth (`core/`) and the validated input
> contracts (`specs/`), each with JSON-Schema validation and unit tests. Still
> **no model, no PyTorch.** Everything here is plain Python + NumPy + pydantic.

### M1.0 — Project plumbing  🤖
- [x] Repo skeleton, `README.md`, `ARCHITECTURE_CRITIQUE.md`, `.gitignore`,
      `pyproject.toml`, import smoke test. *(Done in the founding scaffold.)*
- [ ] `pip install -e ".[dev]"` succeeds; `pytest` green on the smoke test.
- [ ] Add `ruff` + `mypy` config (lint/typecheck the new code as you write it).

### M1.1 — `core/palette.py` → `Palette`  🤖
- [ ] `Palette`: ordered list of RGBA entries (index 0 reserved for transparent),
      `len`, `__getitem__`, equality, `from_list` / `to_list`.
- [ ] Index ↔ RGBA maps; `index_of(rgba)`; `contains(rgba)`.
- [ ] `quantize(rgba_image) -> index_array` (exact match; error/append policy per
      contract). Defer perceptual OKLab merge to M2 (repair); leave a typed stub.
- [ ] Tests: round-trip a known palette; reject > `palette_limit`; index 0 = alpha.

### M1.2 — `core/sprite.py` → `IndexedSprite`  🤖
- [ ] `IndexedSprite`: `indices: uint8[H, W]` + a `Palette` + `canvas` size.
- [ ] Invariant checks: every index `< len(palette)`; shape matches `canvas`.
- [ ] `to_rgba()` (for export/eyeballing) and `from_indexed_png(path)` loader
      (Pillow `mode="P"`), matching the contract's on-disk format.
- [ ] `silhouette()` → boolean mask (non-transparent pixels) — used later by the
      validator and metrics.
- [ ] Tests: load an `assets/m0_exports` item PNG, assert shape/palette/round-trip
      `to_rgba → quantize → indices` is lossless.

### M1.3 — `core/animation.py` → `IndexedAnimation`  🤖
- [ ] `IndexedAnimation`: `frames: list[IndexedSprite]`, **one shared `Palette`**,
      per-frame timing (ms, from the contract), `loop`, `name` (controlled vocab).
- [ ] HARD invariant: all frames share the same palette and canvas; frame count
      matches. Raise on violation (this is the shared-palette rule from §5/§9).
- [ ] `base_frame_index` / identity anchor field.
- [ ] Tests: build from the 4 slime export frames; assert shared palette enforced;
      assert a deliberately mismatched-palette frame is rejected.

### M1.4 — `core/asset.py` → `IndexedAsset` / `AssetIR`  🤖
- [ ] `AssetIR`: the canonical truth — `asset_id`, `asset_type`, the base
      `IndexedSprite`, optional `IndexedAnimation`s, `anchors` (origin/pivot,
      hitbox, hurtbox), `palette`, `provenance`/`license`, `metadata`.
- [ ] Anchors typed per the contract (origin as px **and** normalized; boxes as
      `[x,y,w,h]`).
- [ ] `provenance` mandatory from record #1 (source/license/author) — §6 risk.
- [ ] Construct an `AssetIR` from the M0 slime export end-to-end in a test.

### M1.5 — JSON Schemas  🤖  → `specs/schemas/`
- [ ] `sprite_spec.json` — encode §5 SpriteSpec v0.1, **separating `hard` (canvas,
      palette_limit, transparency, view) from `identity`/soft hints**.
- [ ] `anim_spec.json` — §5 AnimSpec v0.1; `shared_palette` required `true`;
      `name` constrained to the controlled vocabulary; `max_silhouette_shift_px`.
- [ ] `edit_spec.json` — §5 EditSpec v0.1; `operation` enum; `preserve` list;
      `target` scope; `reason`.
- [ ] Every schema carries `spec_version` (`const: "0.1"`).
- [ ] Define the **controlled animation vocabulary** once (idle/walk/jump/hurt/
      death/cast/open/close/spin/glow/flame/blink) and reference it from the schema.

### M1.6 — `specs/models.py` → typed spec objects  🤖
- [ ] pydantic models `SpriteSpec`, `AnimSpec`, `EditSpec` mirroring the schemas.
- [ ] `load(path|dict) -> Spec` that validates against the JSON Schema **and**
      parses into the typed model (schema = wire contract, pydantic = ergonomics).
- [ ] Versioned loader: dispatch on `spec_version`; unknown version → clear error.
- [ ] Tests: the §5 example specs validate; malformed specs (palette_limit missing,
      free-text anim name, `shared_palette: false`) are rejected with useful errors.

### M1.7 — Fixtures & golden files  🤖
- [ ] Turn the M0 hand-made assets into test fixtures under `tests/fixtures/`
      (or reference `assets/m0_exports/` read-only).
- [ ] One golden `SpriteSpec` and one golden `AnimSpec` JSON for the slime that
      round-trip load → dump → load.

### M1 — Definition of done
- [ ] `core/` round-trips a real M0 export: PNG → `IndexedSprite`/`IndexedAnimation`
      → `AssetIR` → back to RGBA, **losslessly**, with shared-palette enforced.
- [ ] All three specs validate the §5 examples and reject crafted-bad inputs.
- [ ] `pytest` green; `ruff`/`mypy` clean on `core/` and `specs/`.
- [ ] No `torch`, no `models/`, no generation logic. Interfaces only in
      `generation/` (the `Generator` ABC stays a stub).

**Gate to M2:** the data contract is code, validated, and tested against reality.
Only then build the deterministic validator + repair skeleton (M2).

---

## Out of scope for M0–M1 (explicitly deferred)
- Any training, any PyTorch, any model file (`static_model.py`/`anim_model.py`).
- The orchestrator and `cli.py` (M4).
- Engine adapters `export/engines/*` (M3+).
- Perceptual palette merge / OKLab (M2 repair).
- Human-eval harness `eval/human.py` (V0.2 territory).

## Traceability
Each M1 task maps to a section of the founding doc:
`core/*` → §11.9 / Appendix A · specs → §5 · shared palette → §5/§9/§11.7 ·
provenance → §6/§11.3 · controlled vocab → §5 · contract-from-reality → §8/§12.
