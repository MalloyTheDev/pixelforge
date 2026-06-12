# DATA_CONTRACT.md  *(TEMPLATE — fill during M0.4)*

> **Status: NOT YET LOCKED.** This file is a template. It must be completed from
> the *real* Aseprite export produced in M0 (see `docs/m0/README.md`), not from
> theory. Every `TODO` below is a decision you make by reading the actual JSON in
> `assets/m0_exports/`. M1 code is built against this document — do not write M1
> types until this is locked and TODO-free.

Founding rationale: `ARCHITECTURE_CRITIQUE.md` §8 (Aseprite pipeline), §6
(storage format), §5 (specs), §9 (validator rules).

---

## 1. Canvas & palette
- **Canvas size(s) in scope for the spike:** `TODO (e.g. 32×32)`
- **Palette limit:** `TODO (e.g. 8)`
- **Index 0 reserved for transparency?** `TODO (yes/no — recommend yes)`
- **Alpha policy:** `TODO (binary only? confirm no fractional alpha in export)`

## 2. On-disk source-of-truth format
- **Indexed PNG (`mode="P"`) + sidecar JSON?** `TODO`
- **Packed array format for training (.npz/Parquet)?** `TODO / deferred`
- **Exact PNG palette ordering guarantee:** `TODO (does Pillow preserve order?)`

## 3. Aseprite `--data` JSON shape (observed)
> Paste the *actual* trimmed structure you saw; record real field names/types.
- **Format chosen:** `TODO (json-array | json-hash)` — and why.
- `frames[*]`:
  - `frame {x,y,w,h}`: `TODO`
  - `spriteSourceSize {x,y,w,h}`: `TODO`
  - `sourceSize {w,h}`: `TODO`
  - `duration` (ms): `TODO`
  - `trimmed` / `rotated`: `TODO`
- `meta`:
  - `size`, `scale`, `format`: `TODO`
  - `app`, `version`: `TODO (record exact version string)`
  - `layers`: `TODO`

## 4. Animations (frameTags)
- `meta.frameTags[*]`: `name`, `from`, `to`, `direction`, `repeat` — observed
  shapes: `TODO`
- **Timing source of truth:** `TODO (per-frame duration ms vs derived fps)`
- **Loop encoding:** `TODO`
- **Controlled animation vocabulary (frozen list):** `idle, walk, jump, hurt,
  death, cast, open, close, spin, glow, flame, blink` — `TODO confirm/trim`

## 5. Anchors via slices
- **Origin/pivot source:** `TODO (slice named "origin", keys[].pivot)`
- **Hitbox/hurtbox encoding:** `TODO (named slices + user data; record real shape
  of meta.slices[*].data and keys[*].bounds)`
- **9-slice `center` used?** `TODO (probably not for sprites — confirm)`
- **Anchor coordinate space:** `TODO (px; also store normalized? origin relative
  to full canvas or to trimmed frame?)`

## 6. Trim policy  *(critical — drives origin correctness)*
- **Do we export trimmed or untrimmed?** `TODO`
- **If trimmed, how is the origin corrected for `spriteSourceSize` offset?** `TODO`
- **Decision + reasoning:** `TODO`

## 7. Shared-palette rule (HARD)
- Confirm the export keeps **one palette across all animation frames.** `TODO`
- How is this verified from the JSON/PNG? `TODO`

## 8. Provenance / license (required from record #1)
- Fields stored per asset: `source`, `license`, `author`, `created`, `tool_version`.
- **Default for self-authored seed assets:** `TODO (e.g. license: CC0)`

## 9. Round-trip definition (for the M3 test)
- A round-trip is: `export → reopen/reimport → anchors + tags + palette intact`.
- **What exactly must be byte/pixel-identical vs. semantically-equal?** `TODO`

---

## Notes / surprises
- `aseprite --version` output: `TODO`
- What surprised me about Aseprite's real output: `TODO (one paragraph)`
- Open questions to revisit at M2/M3: `TODO`

---

**Lock checklist (M0 done):**
- [ ] Every `TODO` above replaced with a real, JSON-cited decision.
- [ ] `assets/m0_exports/` contains the unedited export this doc is based on.
- [ ] Reviewed against `ARCHITECTURE_CRITIQUE.md` §8/§6/§5/§9 for gaps.
