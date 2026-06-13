# Lattice Polynomial Multiplication Skill Workbench

This workbench is for building a new skill library focused on **new polynomial rings** and **new parameter sets**.

## Scope note
The following families are treated as **case studies only** and are **not** the primary target scope:
- Kyber
- Dilithium
- NTRU
- NTRU Prime
- Saber

The work in this workbench should prioritize reusable methods and validation scaffolding that can transfer to novel constructions.

## Pipeline

```text
source-manifest.yml
  -> paper-notes/
    -> archetypes/
      -> evidence-map/
        -> core-references/
          -> platform-references/
            -> SKILL.md (later)
              -> scripts/
                -> templates/
                  -> validation-tasks/
```

## Folder roles

- `source-manifest.yml`
  - Define the initial corpus and constraints for the workbench.
- `paper-notes/`
  - Notes extracted from papers relevant to lattice polynomial multiplication techniques.
- `sources/`
  - Source files and capture artifacts referenced by the notes (scripts, formulas, pseudocode, etc.).
- `generated-skills/`
  - Intermediate generated skill drafts only; no final skills in this stage.
- `validation-tasks/`
  - Tasks and checks to verify correctness, boundary conditions, and assumptions.
- `prompts/`
  - Prompt templates used to generate and refine later workbench outputs.

## Execution process

1. Start with the manifest to fix scope, inputs, and constraints.
2. Convert papers into structured `paper-notes` tied to named techniques and assumptions.
3. Derive common `archetypes` from notes (e.g., multiplication strategies, reduction patterns).
4. Build an `evidence map` that traces claims to source locations.
5. Curate `core references` that are authoritative and stable.
6. Record `platform references` for implementation constraints (language, libraries, APIs).
7. Draft a non-final `SKILL.md` for future synthesis and review.
8. Generate reusable `scripts/templates` from the skill drafts.
9. Add `validation-tasks` to lock in expected behavior and reproducibility.

No final skills are created at this stage; this is a controlled preparation workbench.
