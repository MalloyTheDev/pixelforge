# M0 — Aseprite Empirical Spike (Runbook)

> **This is a human/GUI task.** It cannot run in CI or be done by an agent in a
> headless container — it requires opening Aseprite and drawing. The point of M0
> is to design the data contract against *real* Aseprite output, not a guess.
> Follow the steps, commit the artifacts, then fill in
> [`../DATA_CONTRACT.md`](../DATA_CONTRACT.md).

See `ARCHITECTURE_CRITIQUE.md` §8 and §12 for the rationale.

---

## 0. Prereqs
- Aseprite installed (CLI on `PATH`). Verify and record the version:
  ```bash
  aseprite --version
  ```
  Paste the output into the "Notes" section at the bottom of `DATA_CONTRACT.md`.

## 1. Freeze the spike constraints
- **Canvas:** `32×32` (one size for the whole spike).
- **Palette:** ≤ 8 colors, index 0 = transparent, **binary alpha only**.
- **Style:** outlined, no anti-aliasing, no gradients.

## 2. Make the assets (in the Aseprite GUI)
- **5 items**, one per file: `sword`, `potion`, `key`, `coin`, `shield`.
- **1 slime idle**, 4 frames, **one shared palette across all frames**, squash/
  stretch motion.
- Save sources into `assets/seed/`:
  ```
  assets/seed/item_sword.aseprite
  assets/seed/item_potion.aseprite
  assets/seed/item_key.aseprite
  assets/seed/item_coin.aseprite
  assets/seed/item_shield.aseprite
  assets/seed/slime_idle.aseprite
  ```

## 3. Add game metadata (in the GUI, on the slime)
- **Frame tag** `idle` covering frames 1–4 (set direction + repeat).
- **Slice `origin`** with a **pivot** at the anchor (e.g. bottom-center / feet).
- **Slices `hitbox` and `hurtbox`** as rects; put their role in slice **user data**
  (e.g. `{"role":"hitbox"}`).
- Keep the origin pixel-identical across all 4 frames.

## 4. Export from the CLI
Run from the repo root so paths land in `assets/m0_exports/`.

Slime (sheet + data + tags + slices):
```bash
aseprite -b assets/seed/slime_idle.aseprite \
  --sheet assets/m0_exports/slime_idle.png \
  --sheet-type horizontal \
  --data assets/m0_exports/slime_idle.json \
  --format json-array \
  --list-tags \
  --list-slices \
  --list-layers
```

Items (one combined sheet, or loop per-file):
```bash
aseprite -b assets/seed/item_*.aseprite \
  --sheet assets/m0_exports/items.png \
  --sheet-type packed \
  --data assets/m0_exports/items.json \
  --format json-array \
  --list-slices
```

> Tip: also try `--format json-hash` once and compare — decide in the contract
> which layout you standardize on. Try `--trim` vs no-trim and observe how
> `spriteSourceSize`/`frame` change; this drives the **trim policy** decision.

## 5. Inspect the real JSON
Open `assets/m0_exports/slime_idle.json` and read every field. Pay attention to:
- `frames[*].frame` (`x,y,w,h`), `spriteSourceSize`, `sourceSize`, `duration`,
  `trimmed`, `rotated`.
- `meta.frameTags[*]`: `name`, `from`, `to`, `direction`, `repeat`.
- `meta.slices[*]`: `name`, `color`, `data`, `keys[*].bounds`, `keys[*].pivot`,
  `keys[*].center`.
- `meta.size`, `meta.scale`, `meta.format`, `meta.app`, `meta.version`,
  `meta.layers`.

## 6. Commit the artifacts (unedited)
```bash
git add assets/seed assets/m0_exports
git commit -m "M0: seed Aseprite assets + raw CLI exports"
```
Do **not** hand-edit the exported JSON. We want exactly what Aseprite emits.

## 7. Lock the contract
Fill in [`../DATA_CONTRACT.md`](../DATA_CONTRACT.md) from what you observed, then:
```bash
git add docs/DATA_CONTRACT.md && git commit -m "M0: lock data contract from real export"
```

That closes M0. Proceed to M1 (`docs/roadmap/M0-M1-checklist.md`).

---

### Where to drop artifacts
| Path | Contents |
|------|----------|
| `assets/seed/` | source `.aseprite` files (tracked design artifacts) |
| `assets/m0_exports/` | raw `--sheet` PNGs + `--data` JSON (tracked, unedited) |
| `docs/DATA_CONTRACT.md` | the written contract decision derived from the above |
