"""validation — deterministic rule registry + repair loop (M2).

- ``rules``  — each rule returns a structured violation
  ``{rule, severity, detail, suggested_op}``, never a bare boolean.
- ``repair`` — violations → EditSpec → DETERMINISTIC fix first, model edit last,
  bounded retries, log everything, escalate to human if not converged.

Keep it arithmetic as long as possible (ARCHITECTURE_CRITIQUE.md §9). DRAFT
skeleton until M2 (needs M1 AssetIR + specs first).
"""
