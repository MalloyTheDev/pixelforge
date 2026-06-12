# PixelForge

**A pixel-art asset _compiler_ — not a model.**

PixelForge turns a text description into a validated, game-ready, Aseprite-compatible
sprite/animation package. Learned generators plug into a deterministic pipeline; the
model is **not** the product. The pipeline, the data contract, the validator, and the
exporter are the product.

> Data-contract first. AssetIR first. Validator first. Exporter first. Dataset first.
> **Model second.**
>
> **Data is the project.**

See [`ARCHITECTURE_CRITIQUE.md`](./ARCHITECTURE_CRITIQUE.md) — the founding design doc.

---

## The pipeline

```text
User text
   ↓
Orchestrator / Spec Author        (rules/templates → later an LLM w/ strict JSON-schema validation)
   ↓
SpriteSpec / AnimSpec / EditSpec  (validated data contracts)
   ↓
Generator interface               (swappable: stub → static model → animation model → …)
   ↓
IndexedAsset / AssetIR            (the canonical internal truth: indexed pixels + palette + metadata)
   ↓
Validator
   ↓
Repair
   ↓
Exporter
   ↓
Aseprite-ready package            (sheet + JSON: tags, slices, origin, hitbox, hurtbox, …)
```

The Generator is an **interface** with many possible implementations over time:

| Version | Generator implementation |
|---------|--------------------------|
| V0.1    | hand-made asset library stub |
| V0.2    | static palette-index model |
| V0.3    | animation model conditioned on a base sprite |
| V0.4+   | identity encoder / edit model / advanced tokenizer |

## Capability glossary (names, not guaranteed separate neural nets)

| Name | Meaning |
|------|---------|
| **S2DPM** | Small 2D Pixel Model — the overall capability *family* |
| **S2DPM-Static / -Core** | static sprite generation capability |
| **S2DPAM** | animation capability that consumes a base-sprite identity |
| **SLM-SpecAuthor** | optional existing LLM/rules layer that emits valid specs |
| **PipelineRunner** | deterministic orchestrator |
| **AssetIR / IndexedAsset** | canonical internal truth format |

These are *capability names*, not a promise of three separately trained networks.

---

## Roadmap

| Milestone | Goal | Status |
|-----------|------|--------|
| **M0** | Aseprite empirical spike — hand-make assets, export, inspect real JSON | ⬜ (human/GUI task — runbook ready) |
| **M1** | `specs/` + `AssetIR`, designed *around* real M0 output | ⬜ |
| **M2** | Validator + repair skeleton | ⬜ |
| **M3** | Exporter + round-trip tests | ⬜ |
| **M4** | Orchestrator + stub generator (V0.1) | ⬜ |
| **V0.2** | First static palette-index model | ⬜ |
| **V0.3** | Animation model conditioned on a base sprite | ⬜ |
| **V0.4+** | Identity / edit / advanced modeling | ⬜ |

> **Note on M0:** M0 is deliberately *not code*. It is opening Aseprite, hand-making
> real assets, and exporting real JSON so the data contract is designed against
> reality — not against a guess. The concrete checklist lives in
> [`docs/roadmap/M0-M1-checklist.md`](./docs/roadmap/M0-M1-checklist.md) and the
> step-by-step runbook in [`docs/m0/README.md`](./docs/m0/README.md).

No `models/` directory yet. No PyTorch yet. Reality first.

---

## Repository layout

```text
pixelforge/                 # the importable Python package
├── core/                   # canonical truth: IndexedSprite, IndexedAnimation, Palette, AssetIR
├── specs/                  # validated input contracts (SpriteSpec / AnimSpec / EditSpec) + JSON schemas
├── generation/             # Generator interface (base.py) + hand-made stub (stub.py)
├── validation/             # rules.py (checks) + repair.py (auto-fixes)
├── export/                 # sheet.py, aseprite.py, neutral.py
└── eval/                   # metrics.py

assets/                     # seed hand-made assets + raw M0 Aseprite exports
docs/                       # design docs, roadmap, M0 runbook
tests/                      # round-trip + contract tests
```

> The `core/`, `specs/`, etc. modules are currently **documented skeletons**. Their
> concrete field definitions are intentionally left as DRAFT until M0 produces real
> Aseprite JSON — designing them now would be guessing the contract.

---

## Quickstart (developers)

```bash
# Python 3.10+
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest          # the skeleton ships with a passing import smoke test
```

## Status

**Pre-M0.** Foundation scaffold only. The next real artifact is *exported Aseprite JSON*
from the M0 spike, not more code. See the M0 runbook to produce it.
