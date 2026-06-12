# Pixel-Art Asset Generation System — Architecture Critique

A deep review of the proposed plan. Written to be useful as a founding design
document for the fresh repo. No cheerleading. The goal is to find what breaks
later if it is designed wrong now.

---

## 1. Short diagnosis of the current plan

**What is right, and genuinely right:**

- **Spec-first, pipeline-first.** Treating the system as `request → spec →
  generate → validate → repair → export` instead of "AI makes pixels" is the
  correct mental model and the single best decision in the plan.
- **V0.1 with zero learned components.** Building schemas, a validator, an
  exporter, and hand-made example assets *before* any model is exactly the
  discipline most people skip and regret. Keep this. Make it more ruthless, not
  less.
- **Palette-index instinct.** Wanting the model to predict indexed pixels rather
  than raw RGB is correct and is, as it turns out, the same instinct behind the
  current state-of-the-art in palette-controlled pixel generation.
- **Starting with items, not characters.** Items are the MNIST of this domain:
  small, iconic, no anatomy, no faces, no directionality. Right call.

**What is wrong, or will hurt later:**

1. **The acronym model-stack is your biggest self-inflicted wound.** Naming
   `SLM-Orchestrator / S2DPM-Core / S2DPAM-Anim` as a "model family" tricks you
   into believing you must train three neural networks. You do not. You need to
   train **at most one** generation model for a long time, possibly two much
   later. The orchestrator is almost certainly **not** a model you train at all.
   The acronyms are reifying components into trained models before you know which
   components even *need* to be models.

2. **You designed a modeling project. You actually have a data-curation
   project.** Almost all of your design energy is spent on architecture (item 24
   of your list) and almost none on data. For pixel art specifically, this is
   backwards. There is no large, clean, consistently-styled, palette-controlled,
   animation-aligned pixel-art dataset in existence. The most-cited character
   sprite dataset in the research literature ("Tiny Hero") is on the order of a
   *thousand* paired images, and researchers repeatedly note it is the only one
   readily available, forcing them to scrape and assemble parts by hand. **Your
   model architecture is the easy 20%. The data is the project.**

3. **"Game-ready" is 80% boring pipeline, and you filed it under secondary.**
   The gap between "model emits plausible pixels" and "asset a game engine can
   import" is enormous, and almost all of that gap is specs, validator, origins,
   hitboxes, sheet packing, and export adapters — the parts you are treating as
   support work. They are the product. The model is a feature of the product.

4. **Animation identity consistency is the real boss fight, and you've filed it
   as a validator checkbox.** Generating four idle frames that are recognizably
   the *same* slime is the hard, partially-unsolved problem here. A validator can
   *detect* drift; it cannot *prevent* it. Prevention lives in representation,
   conditioning, and training — decisions you have to make up front.

5. **You're trying to pick the final architecture now.** Questions 4–9 read as
   "which one is correct." None of them is correct yet, because you have no data
   and no evaluation. The architecture is downstream of the data and the metric.

Net: the *shape* of your thinking is mature. The *emphasis* is inverted. Spend
less on the model taxonomy, far more on data contracts, data acquisition, and
evaluation.

---

## 2. Corrected architecture

Stop thinking "model stack." Think **data contracts + pluggable components behind
interfaces.** Most boxes are functions; only one or two will ever be models.

```
                  ┌──────────────────────────────────────────────┐
   user text  ──► │ Orchestrator   (NOT a trained model, for now)  │
                  │  - natural language → validated Spec           │
                  │  - impl A: rules/templates                     │
                  │  - impl B: existing LLM + JSON-schema validation│
                  └───────────────┬──────────────────────────────┘
                                  │  SpriteSpec / AnimSpec / EditSpec  (the contract)
                                  ▼
                  ┌──────────────────────────────────────────────┐
                  │ Generator   (the ONLY part that must be a model)│
                  │  interface: spec (+ optional base sprite) → IndexedAsset│
                  │  impl A (V0.1): hand-made asset library stub   │
                  │  impl B (V0.2): static palette-index model     │
                  │  impl C (V0.3+): animation model, conditioned  │
                  │                 on the base sprite identity    │
                  └───────────────┬──────────────────────────────┘
                                  │  IndexedAsset (in-memory, index arrays + palette)
                                  ▼
                  ┌──────────────────────────────────────────────┐
                  │ Validator   (deterministic first)              │
                  │  rule registry → structured violations         │
                  └───────────────┬──────────────────────────────┘
                                  │  violations
                                  ▼
                  ┌──────────────────────────────────────────────┐
                  │ Repair   (violations → EditSpec → re-gen/edit) │
                  │  deterministic fixes first, model edits last   │
                  └───────────────┬──────────────────────────────┘
                                  │  validated IndexedAsset
                                  ▼
                  ┌──────────────────────────────────────────────┐
                  │ Exporter                                       │
                  │  engine-neutral package → Aseprite / Godot / …  │
                  └──────────────────────────────────────────────┘
```

The two architectural rules that matter most:

- **Define `Generator`, `Validator`, `Exporter`, `Orchestrator` as interfaces.**
  V0.1 ships with a stub `Generator` that pulls from a hand-made asset library.
  V0.2 swaps in a model behind the *same interface* without touching the
  pipeline. If you do not do this, every model experiment will force a pipeline
  rewrite.

- **The Spec is the spine.** It outlives every model, every framework, every
  architecture decision. Version it. Validate it with JSON Schema. The day you
  throw away your first model (you will), the Spec and the pipeline survive.

---

## 3. Recommended model stack

Reframed as "what is actually a model, and when."

| Component | Is it a trained model? | When | Why |
|---|---|---|---|
| Orchestrator | **No** (rules) → optionally an *existing* LLM | V0.1 / V0.4 | Spec emission is a parsing/structuring task. An off-the-shelf LLM with strict JSON-schema validation does this today. Training a small LM to emit specs is a multi-month detour that buys you nothing until you have a product. |
| Static generator | **Yes** — one model | V0.2 | This is the first and most important model you actually build. |
| Animation generator | **Yes** — eventually, conditioned on the static base | V0.3+ | A model that animates a given base identity. Possibly the same backbone in a different mode. |
| Identity / consistency encoder | **Maybe**, later | V0.4+ | Used to *measure* drift and to generate variations of one identity. Not an early milestone. |
| Validator | **No** (deterministic) → ML heuristics later | V0.1 | Most game-readiness checks are arithmetic. Keep it that way as long as possible. |

**On the orchestrator being "the only conversational layer":** correct, but draw
the conclusion all the way. If it is the only conversational layer, it does not
need to be *small* or *yours*. It needs to be *reliable at emitting valid specs*.
That is a prompting + schema-validation problem, not a model-training problem.
Do not write "SLM-Orchestrator" as if you are training an SLM. You are not, and
you should not, until much later if ever.

---

## 4. Whether to split S2DPM and S2DPAM

Short answer: **the capability is separate, the codebase is shared, and the
representation must be compatible.**

- **Static and animation are genuinely different problems.** Static = create an
  identity from nothing. Animation = move an *existing* identity over time
  without destroying it. Different conditioning, different losses, different
  failure modes. So: yes, separate them.

- **But do NOT let the animation model "invent every frame independently."** You
  already sense this. The failure mode is brutal: independently-conditioned
  frames drift, flicker, and lose identity. The animation model must take the
  **base sprite as conditioning** (image-to-image lineage, e.g. Pix2Pix for
  sprites) and ideally generate the **whole frame sequence jointly** so it can
  enforce temporal coherence.

- **The trap to avoid:** training the two as independent silos with incompatible
  representations. If the animation model has no anchor to the static model's
  identity (its latent, or literally its output sprite), drift gets *worse*, not
  better. Design the static model so its output (and later its embedding) is
  directly usable as conditioning for the animation model.

So the naming should be something like: one family, two heads/modes — a base
generator and an animation generator that consumes the base. The "S2DPM is the
family, S2DPAM is the animation specialization" framing (your Q3) is fine **as
long as it means shared representation, not shared weights you pretend are one
model.**

---

## 5. SpriteSpec / AnimSpec / EditSpec recommendations

Three principles before the schemas:

1. **Separate hard constraints from soft preferences.** Canvas size and palette
   limit are *hard* (validator-enforced, guaranteed). "Looks menacing" is *soft*
   (a style hint to the generator). Mixing them in one flat object causes endless
   downstream confusion. Put hard constraints where the validator reads them and
   soft hints where the generator reads them.

2. **Version every spec from day one** (`spec_version: "0.1"`). You will change
   them. Versioned specs let old assets and records stay loadable.

3. **Repair and user-edit are the same operation.** Your EditSpec should be the
   format that *both* a human ("make it bluer") and the repair loop ("palette
   exceeds limit") emit. This unification is something the original plan misses,
   and it simplifies the whole system.

### SpriteSpec v0.1

```json
{
  "spec_version": "0.1",
  "asset_id": "green_slime_0001",
  "asset_type": "enemy",
  "hard": {
    "canvas": [32, 32],
    "palette_limit": 8,
    "transparency": "binary",
    "view": "side"
  },
  "identity": {
    "subject": "slime",
    "color_family": ["green"],
    "silhouette_hint": "rounded blob, wider than tall",
    "style_tags": ["fantasy", "16bit", "outlined"]
  },
  "anchors": {
    "origin": [16, 28],
    "hitbox": [8, 14, 16, 14],
    "hurtbox": [6, 10, 20, 18]
  },
  "palette": {
    "mode": "auto",           // or "locked"
    "locked_palette": null     // [[r,g,b,a], ...] when mode == "locked"
  },
  "seed": 1234
}
```

### AnimSpec v0.1

```json
{
  "spec_version": "0.1",
  "asset_id": "green_slime_0001",
  "base_ref": "green_slime_0001/base",   // identity anchor
  "shared_palette": true,                 // HARD rule: one palette for all frames
  "animations": [
    {
      "name": "idle",                     // from a controlled vocabulary
      "frames": 4,
      "timing": { "mode": "fps", "fps": 6 },  // or "per_frame_ms": [120,120,...]
      "loop": true,
      "motion": "squash_stretch",
      "origin_policy": "fixed",           // fixed | per_frame
      "max_silhouette_shift_px": 3        // anti-drift budget
    }
  ]
}
```

Notes that matter:

- **`shared_palette` is a hard rule, not an option.** Frames that each pick their
  own palette flicker and break export. Lock one palette per asset.
- **Animation `name` comes from a controlled vocabulary** (idle/walk/jump/hurt/
  death/cast/open/close/spin/glow/flame/blink…). Free-text animation names will
  rot your dataset and your engine adapters.
- **`max_silhouette_shift_px`** turns "don't drift" into a checkable number.

### EditSpec v0.1

```json
{
  "spec_version": "0.1",
  "target": { "asset_id": "green_slime_0001", "scope": "all" }, // or {"animation":"idle","frames":[1,2]}
  "operation": "reduce_palette",   // recolor | palette_swap | resize_canvas |
                                   // shift_origin | add_frames | fix_transparency |
                                   // redraw_region | reduce_palette
  "params": { "target_count": 8, "method": "perceptual_merge" },
  "preserve": ["identity", "silhouette", "origin"],  // what must NOT change
  "reason": "validator: palette_limit_exceeded (9 > 8)" // empty for human edits
}
```

The `preserve` list is the most important field — it is what lets a repair fix
one thing without nuking everything else.

---

## 6. Dataset strategy

This is the make-or-break section, and the literature is blunt about it: usable
pixel-art data is scarce, character/animation data with frame correspondence
barely exists, and what exists is small and license-encumbered.

**Hard truths:**

- You will not find a ready-made dataset that fits. Plan to **build and curate**
  one. This is a multi-month effort and is the actual project.
- **Licensing is a real risk you did not mention once.** Most sprite sheets you
  can scrape are copyrighted game assets. For a "serious tool" you intend to
  ship, training on scraped commercial sprites is a liability. Track provenance
  and license on **every** record from day one. Prefer CC0 / public-domain /
  self-authored / procedurally-generated data.
- **Consistency beats volume for pixel art.** A small, *stylistically uniform*,
  palette-disciplined dataset will train a clean small model. A large pile of
  mixed-style scraped sprites trains mush, because pixel art is a tight, low-
  tolerance distribution.

**Practical acquisition ladder (cheapest, cleanest first):**

1. **Hand-author a seed set** in Aseprite (your V0.1 examples). This doubles as
   ground truth for the export round-trip *and* the first training morsels.
2. **Procedural / parts-based assembly.** This is the proven trick from the
   sprite-GAN literature: build a library of palette-locked parts (slime bodies,
   eyes, highlights; sword blades, hilts, pommels) and combinatorially assemble
   thousands of consistent, license-clean sprites. This gives you volume *and*
   built-in part labels.
3. **CC0 asset packs** (e.g. open game-art collections) with provenance recorded.
4. **Synthetic-from-vector / pixelization** only as augmentation, knowing it
   introduces style noise.

**Storage format** (and your Q13/Q14):

Store the *index array*, not RGB, as the source of truth.

- **On disk:** indexed PNG-8 (lossless, palette-exact, human-inspectable) **+**
  a sidecar JSON manifest. Or a packed `.npz`/Parquet of `uint8` index arrays
  for fast loading. Keep both: PNG for eyeballing, packed for training.
- **Static training record:**

  ```json
  {
    "id": "...", "indices_ref": "items/sword_0001.png",
    "palette": [[0,0,0,0],[20,18,24,255], ...],
    "canvas": [32,32], "asset_type": "item", "subject": "sword",
    "style_tags": ["16bit","outlined"],
    "provenance": {"source":"self_authored","license":"CC0","author":"you"}
  }
  ```

- **Animation training record:** frames (shared palette), `anim_name`, timing,
  loop, `base_frame_index`, origin per frame, and **frame alignment metadata**
  (so the model learns correspondence, not just a pile of frames).

**Augmentation caveat:** horizontal flips are usually safe. Rotations and scaling
*break* pixel-art style (they introduce non-grid-aligned, anti-aliased pixels).
The literature uses small rotations to inflate data and openly admits it harms
style. For a tool whose entire point is style fidelity, be very conservative.

---

## 7. Training strategy

**Sequence the learning to what the next milestone needs. You do not need
diffusion or VQ-VAE to start.** Here is the ladder, easiest viable first.

**Static model (V0.2) — recommended first architecture:**

> **A small autoregressive transformer over palette indices**, or a tiny
> conditional U-Net operating in index space.

Why this, concretely:

- A 32×32 sprite with an 8-color palette is **1024 tokens over a vocab of ~8–16**.
  That is trivially small for a transformer. You can train it on a laptop GPU.
- **Palette discipline is free by construction.** The output is literally a
  palette index, so anti-aliasing and off-palette colors are *impossible*, not
  policed. This deletes an entire class of validator failures before they exist.
  This is the single biggest reason to love the index representation, and it is
  exactly why current research that wants strict palettes parameterizes pixels as
  a distribution over palette entries (e.g. an `H×W×n` significance tensor sampled
  with **Gumbel-softmax**, as in SD-πXL) rather than generating RGB and snapping.
- **Known weakness:** raster-order autoregression has weak *global* planning (it
  is hard to commit to a silhouette top-down). At 32×32 this is fine. It degrades
  as canvas grows. Note it; you may switch backbones at V0.4+.

**Why NOT diffusion as the first model:** standard RGB diffusion *fights* pixel
art — it naturally produces smooth, anti-aliased, off-palette output, and recent
work explicitly finds that prompt engineering, LoRA fine-tuning, and naive score
distillation **cannot enforce a strict palette or resolution.** You then bolt on
quantization, which is lossy and ugly. Diffusion *can* do excellent pixel art,
but only with palette-aware machinery (Gumbel-softmax palette sampling, OKLab
perceptual processing, palette-informed conditioning). That is a V0.4+ topic once
you understand the tradeoffs — not a first model for someone learning the stack.

**Animation model (V0.3+):**

- **Condition every frame on the base sprite** and generate the **sequence
  jointly** (temporal attention or a sequence decoder over frames) so the model
  can keep frames coherent.
- **Loss = per-frame reconstruction + a temporal/identity consistency term**
  (penalize unexplained change between adjacent frames; later, penalize identity-
  embedding distance from the base).
- **"Delta" framing** often helps: predict the *change* from the base rather than
  the whole frame, so "stay the same" is the cheap default.

**Evaluation — build this early, it is a named gap:**

- **FID is a weak metric for pixel art** (it is meant for thousands of natural
  images; pixel datasets are tiny and the distribution is discrete). Research
  uses it but flags this constantly.
- Build **task-specific deterministic metrics**: palette adherence %, silhouette
  IoU between consecutive frames, origin stability, transparency cleanliness.
- Build a **human eval harness** (a tiny grid UI: show generated vs. reference,
  click good/bad). Without an eval loop you cannot tell whether any change helped.
  This is the difference between a project and a slot machine.

---

## 8. Aseprite / export pipeline

Do the empirical work *before* you design the format. Open Aseprite, make a real
asset, export it from the CLI, and read the actual JSON. Design your contract
from that reality, not from theory.

**What Aseprite gives you (and your Q15):**

- `Aseprite --batch sprite.aseprite --sheet sheet.png --data data.json` produces
  a sprite-sheet PNG + a JSON describing each frame's rect and duration, plus
  `meta` (size, scale, **frameTags** = your animations with from/to/direction),
  and **slices**.
- **`slices` are your friend for game metadata.** Aseprite slices carry a rect,
  an optional **pivot**, optional 9-slice center, and arbitrary **user data**.
  Map origin/pivot → slice pivot; map hitbox/hurtbox → named slices with user
  data. This means a round-trip through Aseprite preserves your game anchors.

**Export ladder (don't over-reach):**

1. **V0.1:** emit the Aseprite-format JSON (frames + frameTags + slices) and a
   **Lua import script** that rebuilds layers/tags/slices in Aseprite. This is
   robust and easy.
2. **Later:** consider writing the binary `.aseprite` file directly. The format
   is documented but fiddly. Not worth it early.

**Game-engine export (your Q16):** emit **one engine-neutral package**, then
write thin per-engine adapters.

- Engine-neutral package = atlas PNG + per-frame UV rects + animation clips
  (name → frame indices + per-frame ms + loop) + origin (px and normalized) +
  collision shapes + `pixels_per_unit`.
- Adapters: Godot (`SpriteFrames` `.tres` / `AnimatedSprite2D`), Unity (sprite
  atlas + `AnimationClip` + `.meta`), etc.
- **Rule:** never bake engine-specific assumptions into the core. The neutral
  package is the contract; adapters are disposable.

---

## 9. Validation and repair strategy

**Validator rules (your Q17) — keep deterministic as long as possible:**

- Canvas size matches spec.
- Palette: ≤ limit; every pixel maps to a valid palette index; **one shared
  palette across an animation**.
- Transparency: binary alpha only (no fractional alpha, no AA halos around the
  silhouette).
- No blur / no anti-aliasing: free if you stay in index space; otherwise detect
  via unique-color count and gradient smoothness.
- Frame integrity: all frames same canvas; frame count matches spec per
  animation.
- Anchor sanity: origin/pivot inside canvas; hitbox/hurtbox inside canvas,
  non-zero, roughly inside the silhouette.
- Drift: consecutive-frame silhouette IoU within bounds;
  `silhouette_shift ≤ max_silhouette_shift_px`.
- Metadata: validates against the JSON Schema.
- (Later, heuristic) readability: outline closure, contrast, silhouette coverage.

Each rule returns a **structured violation** (`{rule, severity, detail, suggested_op}`),
not a boolean. The suggestion is what feeds repair.

**Repair loop (your Q18):**

```
generate → validate → if clean: done
                     → else: violations → map to EditSpec(s)
                            → DETERMINISTIC fix if possible   (snap palette,
                              clean alpha, recenter origin, pad canvas)
                            → else MODEL edit, constrained by `preserve`
                            → re-validate
                            → bounded retries (cap, e.g. 3)
                            → escalate to human if not converged
log everything (input spec, each attempt, each violation, each fix)
```

Two rules that keep this sane:

- **Deterministic before generative.** A palette-count violation is often fixable
  by perceptual color merging — don't regenerate the whole sprite to fix one
  color. Regenerate only when arithmetic can't.
- **Cap iterations and log.** An unbounded repair loop is an infinite money/time
  pit. Escalate to a human rather than spin.

---

## 10. Roadmap from V0.1 to advanced versions

Your version numbering is good. The correction is to insert a **Milestone 0
empirical spike** (the same discipline you used before standing up the audio
app) and to make V0.1 even more bloodless than you wrote it.

**First 5 milestones (your Q22):**

- **M0 — Empirical spike (days, not weeks).** Hand-make ~5 items and one animated
  slime in Aseprite. Export via CLI. Read the real JSON. Decide the data contract
  from what Aseprite actually emits. Deliverable: a documented, real export + a
  written data-contract decision.
- **M1 — Data model + specs.** `IndexedSprite`, `IndexedAnimation`, `Palette`,
  and SpriteSpec/AnimSpec/EditSpec with JSON Schema validation + unit tests.
- **M2 — Validator + repair skeleton.** The deterministic rule registry above,
  plus deterministic-only repairs. Tests that feed it deliberately broken assets.
- **M3 — Exporter.** Sheet packer + Aseprite JSON/Lua + engine-neutral package +
  a **round-trip test** (export → reopen in Aseprite → anchors intact).
- **M4 — Orchestrator v1 + stub generator.** Rules-or-LLM → validated spec, and a
  stub `Generator` that pulls from your hand-made library. **End of M4: the full
  pipeline runs end-to-end with no trained model.** You have a working product
  with fake brains. This is the most important milestone.

Then:

- **V0.2 — first real static model** behind the `Generator` interface (palette-
  index transformer). Items only.
- **V0.3 — animation model**, conditioned on the base; simple loops (idle,
  bounce, glow, spin, squash/stretch).
- **V0.4 — animated enemies/props**, identity encoder for consistency scoring,
  optionally palette-aware diffusion if warranted.
- **V0.5+ — walk/attack/cast/death, multi-direction, stronger identity
  consistency, engine importers.**

**What to avoid in V0.1 (your Q20), expanded:** no training of any kind; no SLM;
no diffusion; no characters; no walk cycles; no multi-direction; no large
canvases; no fancy UI; no "make it general." V0.1 proves the *pipeline* with hand-
made assets and a green round-trip. That's the whole thing.

---

## 11. Things you are missing or underestimating

In rough order of how much they will hurt:

1. **Data is the project; modeling is the easy part.** Re-read section 6. Internalize it.
2. **Evaluation has no clean metric.** Build human-in-the-loop + deterministic
   metrics early, or you'll be tuning blind.
3. **Training-data licensing is a real, shippable-product risk.** Track
   provenance/license per record from record #1.
4. **The acronyms over-commit you to three trained models.** You need ~one.
5. **The orchestrator should not be a trained model** for a long time, maybe
   ever. It's a function with a schema.
6. **Repair and user-edit should share the EditSpec path.** Unify them.
7. **One shared palette per animated asset** is a hard rule you hadn't stated.
8. **"Game-ready" ≠ pretty pixels.** Origins, pivots, collision shapes, pixels-
   per-unit, and clean round-trips are most of the value, and they're unglamorous.
9. **Native low-res + palette indices is a superpower — lean all the way in.**
   It deletes blur/AA/off-palette bugs *by construction*. Generating in RGB and
   snapping throws this away.
10. **Origin/pivot consistency across frames** is subtle and game-critical; a
    one-pixel origin wobble makes a character "vibrate" in-engine.
11. **Start even smaller than you think.** Three item categories, one animation,
    one canvas size. Breadth later.
12. **Compute and skills ramp** is real but tractable — the first model is small
    enough to train locally, which is a gift of this domain. Don't talk yourself
    into a big-model mindset.

---

## 12. Concrete next steps

1. **Run M0 today-ish.** In Aseprite, hand-make 5 items + 1 four-frame slime
   idle. Export with the CLI (`--sheet`, `--data`, `--list-tags`, slices for
   origin/hitbox). Save the real JSON into the repo.
2. **Lock the data contract** from that JSON. Write it down as
   `docs/DATA_CONTRACT.md`.
3. **Write the three JSON Schemas** (SpriteSpec/AnimSpec/EditSpec v0.1) and a
   validator that loads and checks them.
4. **Stand up the repo skeleton** with the four interfaces (`Generator`,
   `Validator`, `Exporter`, `Orchestrator`) and a stub `Generator` backed by your
   M0 hand-made assets.
5. **Get the pipeline green end-to-end** with hand-made assets before importing
   PyTorch. Round-trip test must pass.
6. **Only then** begin the PyTorch ramp toward the static palette-index model:
   NumPy/array thinking → categorical cross-entropy → a tiny transformer over
   index tokens → train on items → evaluate with your harness.

---

## Appendix A — Cleanest fresh repo architecture (your Q21)

> **Note (founding repo).** This is the *target* layout. The repo is being stood
> up with a deliberately reduced subset first (see `README.md` → "Repository
> layout"): no `orchestrator/`, `cli.py`, `data/`, `export/engines/`,
> `static_model.py`, `anim_model.py`, or `eval/human.py` yet. Those arrive at the
> milestone that needs them (orchestrator + cli at M4; engines at M3+; the model
> files at V0.2/V0.3). Reality first.

```
pixelforge/                      # pick a real name; drop the acronyms
  core/
    sprite.py          # IndexedSprite: uint8[H,W] + Palette
    animation.py       # IndexedAnimation: frames + shared palette + timing
    palette.py         # Palette ops, perceptual merge (OKLab), index maps
    asset.py           # IndexedAsset: sprite(s) + anchors + metadata
  specs/
    schemas/           # sprite_spec.json, anim_spec.json, edit_spec.json
    models.py          # typed spec objects + load/validate
  orchestrator/
    base.py            # Orchestrator interface
    rules.py           # rule/template impl (V0.1)
    llm.py             # LLM-backed impl (V0.4) → emits + validates spec
  generation/
    base.py            # Generator interface: (spec, base?) -> IndexedAsset
    stub.py            # hand-made-library impl (V0.1)
    static_model.py    # palette-index model (V0.2)
    anim_model.py      # animation model (V0.3+)
  validation/
    rules.py           # rule registry -> structured violations
    repair.py          # violations -> EditSpec -> fix loop
  export/
    sheet.py           # sprite-sheet packer
    aseprite.py        # Aseprite JSON + Lua import script
    neutral.py         # engine-neutral package
    engines/godot.py   # adapters
    engines/unity.py
  eval/
    metrics.py         # palette adherence, silhouette IoU, origin stability
    human.py           # tiny review-grid harness
  cli.py
  data/                # records, manifests, provenance
  assets/              # hand-made seed assets (M0)
  tests/               # round-trip, validator-on-broken-assets, schema tests
  docs/                # DATA_CONTRACT.md, DESIGN.md, this critique
```

## Appendix B — Math / modeling to learn, in order (your Q24)

You've done MAT 350 (linear algebra) and CS 210 — lean on the linear algebra hard
(tensors, matmul, embeddings are just linear algebra). Learn in milestone order:

1. NumPy array thinking; images as `uint8` arrays; indexed color.
2. Probability basics; softmax; **cross-entropy** (a sprite model predicts a
   categorical distribution over palette indices — this is the whole idea).
3. PyTorch fundamentals: tensors, autograd, `nn.Module`, training loop,
   `Dataset`/`DataLoader`.
4. Sequence modeling: tokens, embeddings, attention, the transformer
   (next-token = next-palette-index).
5. Conv nets / U-Net for image-to-image (the animation conditioning path).
6. Representation learning: autoencoders → **VQ-VAE** (discrete latents) → VQGAN.
7. Generative families (breadth, not depth, until needed): autoregressive
   (PixelCNN), VAE, GAN basics, diffusion (DDPM → latent diffusion → conditioning).
8. Evaluation: why FID is weak here; human eval; task-specific metrics.

You do **not** need diffusion or VQ-VAE to ship V0.2. You need NumPy + PyTorch +
cross-entropy + a small transformer.

## Appendix C — Papers, projects, datasets to study (your Q25)

**Foundational architectures (the ground-up reading list):**

- *Attention Is All You Need* (Vaswani et al., 2017) — the transformer.
- *PixelCNN / PixelRNN* (van den Oord et al., 2016) and *PixelCNN++* —
  autoregressive image generation; the direct ancestor of palette-index AR.
- *Neural Discrete Representation Learning* (VQ-VAE, van den Oord et al., 2017)
  and *VQ-VAE-2* — discrete latents.
- *Taming Transformers for High-Resolution Image Synthesis* (VQGAN, Esser et al.,
  2021) — VQ + transformer, the "real" scaling answer for later.
- *Denoising Diffusion Probabilistic Models* (Ho et al., 2020), *Latent
  Diffusion / Stable Diffusion* (Rombach et al., 2022), *ControlNet* (Zhang et
  al., 2023) — diffusion + conditioning.
- *Image-to-Image Translation with Conditional Adversarial Networks* (Pix2Pix,
  Isola et al., 2017) — the conditioning path for animating a base sprite.

**Pixel-art-specific work (read these — they map almost 1:1 to your plan):**

- *SD-πXL: Generating Low-Resolution Quantized Imagery via Score Distillation*
  (Binninger & Sorkine-Hornung, SIGGRAPH Asia 2024) — palette-as-tensor +
  Gumbel-softmax, strict palette/resolution constraints. This is the closest
  thing to your "palette-index model done right."
- *Pixel VQ-VAEs for Improved Pixel Art Representation* (2022) — VQ-VAE tuned for
  pixel art; relevant to your VQ-VAE option and to dataset preprocessing choices.
- *PixDiff-PIG: Palette-Informed Diffusion for Pixel Art Generation* (2025) —
  palette-informed diffusion, OKLab color space; names "palette drift" as the
  enemy.
- Serpa & Rodrigues, *Towards Machine-Learning Assisted Asset Generation for
  Games: A Study on Pixel Art Sprite Sheets* (SBGames 2019) and follow-ups
  (*Generating Pixel Art Character Sprites using GANs*; *A Missing Data
  Imputation GAN for Character Sprite Generation*, 2024) — the practical realities
  of sprite datasets, Pix2Pix for sprites, and the "Tiny Hero" dataset.
- *Imputation of missing pixel art character poses with differentiable palette
  quantization* (Coutinho et al., 2025) — differentiable palette quantization.

**Datasets / sources:** "Tiny Hero" (small, ~900 paired directional sprites);
Pokémon sprite collections (used in the Pixel VQ-VAE work, ~tens to hundreds of
thousands after augmentation); CC0 open-game-art packs. Treat all of these as
*starting points and benchmarks*, not as your production training set — and
record license/provenance on everything.

**Tools / libraries:** PyTorch, NumPy, Pillow, einops; Aseprite (CLI + Lua API +
its documented file format); a small custom sheet packer. Note that off-the-shelf
SDXL pixel-art checkpoints/LoRAs exist (e.g. on Civitai) — these are exactly the
"duct-tape an API and pretend it's my model" path you said you want to avoid, and
the research above explains *why* they fall short on strict palette/resolution.
Worth knowing they exist; not worth building on.
