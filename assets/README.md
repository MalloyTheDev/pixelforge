# assets/

Hand-made seed assets and raw M0 exports. **These are tracked design artifacts**
— the founding "data is the project" record (`ARCHITECTURE_CRITIQUE.md` §6).

| Path | Contents | Tracked? |
|------|----------|----------|
| `seed/` | source `.aseprite` files (5 items + 1 slime idle) | yes |
| `m0_exports/` | raw `--sheet` PNG + `--data` JSON from the Aseprite CLI, **unedited** | yes |

The exports in `m0_exports/` are the ground truth the data contract
(`docs/DATA_CONTRACT.md`) is written against, and the round-trip target for the
M3 exporter test. Do not hand-edit them.

Provenance: seed assets are self-authored. Record `license` (default CC0) and
`author` per asset once the asset manifest format is locked in M1.

See the runbook: `docs/m0/README.md`.
