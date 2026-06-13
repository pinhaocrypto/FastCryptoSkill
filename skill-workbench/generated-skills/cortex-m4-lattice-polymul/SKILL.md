---
name: cortex-m4-lattice-polymul
description: Cortex-M4 / Armv7E-M engineering workflow for lattice polynomial multiplication on new polynomial rings and parameter sets, covering scalar DSP cost modeling, modular arithmetic, transform selection, register/stack tradeoffs, memory limits, and range validation. Existing schemes are case studies only; the skill is intended for new polynomial rings and parameter sets.
---

# Cortex-M4 Lattice Polynomial Multiplication

## Trigger conditions

Use this skill when the user asks Codex to design, implement, optimize, or
review lattice polynomial multiplication for Cortex-M4 or Armv7E-M targets.

Use it for scalar DSP-style multiplication kernels, embedded NTT decisions,
schoolbook/Karatsuba/Toom/TMVP choices, modular arithmetic, register and stack
tradeoffs, range proofs, and constant-time review for new rings or parameter
sets.

## Non-goals

- Do not import AArch64 Neon lane-layout or vector-register rules.
- Do not use existing schemes as the main structure; they are case studies only.
- Do not assume transform-heavy methods beat scalar or recursive methods on
  Cortex-M4.
- Do not hide stack, scratch, flash, RAM, or table-footprint costs.

## Workflow

1. If algebraic intake is missing, first use the core skill's
   `references/new-ring-intake.md`.
2. Read `references/m4-platform-model.md`.
3. For algorithm cost decisions, read `references/m4-dsp-cost-model.md` and
   `references/m4-transform-selection-for-new-rings.md`.
4. For modular arithmetic, read `references/m4-mulmod-patterns.md`.
5. For embedded implementation constraints, read
   `references/m4-register-stack-tradeoff.md`.
6. For proof obligations, read `references/m4-range-proof-notes.md`.
7. Use `references/case-studies/README.md` only for archetype examples.

## References to read first

- Always read `references/m4-platform-model.md`.
- Then read `references/m4-dsp-cost-model.md` before selecting algorithms.
- Read `references/m4-register-stack-tradeoff.md` before proposing recursive,
  table-heavy, or unrolled implementations.

## Validation expectations

Require a scalar reference comparison, worst-case coefficient tests, explicit
32-bit/64-bit range bounds, stack/scratch/table accounting, constant-time branch
and memory review, and full-path Cortex-M4 benchmarks that include conversion,
transform/decomposition, target reduction, and output normalization.
