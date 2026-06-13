---
name: aarch64-neon-lattice-polymul
description: AArch64 Armv8-A and Armv9-A Advanced SIMD / Neon engineering workflow for lattice polynomial multiplication on new polynomial rings and parameter sets, covering feature policy, Neon cost modeling, modular multiplication patterns, layouts, transform selection, and range validation. Existing schemes are case studies only; the skill is intended for new polynomial rings and parameter sets.
---

# AArch64 Neon Lattice Polynomial Multiplication

## Trigger conditions

Use this skill when the user asks Codex to design, implement, optimize, or
review lattice polynomial multiplication for AArch64 Armv8-A or Armv9-A
Advanced SIMD / Neon.

Use it for Neon NTTs, incomplete NTTs, modular multiplication kernels,
coefficient layouts, table layouts, transform selection, range proofs, and
constant-time review for new rings or parameter sets.

## Non-goals

- Do not use SVE, SVE2, or SME unless the user explicitly requests those
  targets.
- Do not import Cortex-M4 scalar DSP tradeoffs as Neon layout rules.
- Do not organize guidance around existing schemes; they are examples only.
- Do not copy scheme-specific root tables, cutoffs, constants, or reductions.
- Do not over-schedule manually when the user wants Slothy. Stop after
  instruction selection and layout planning.

## Workflow

1. If algebraic intake is missing, first use the core skill's
   `references/new-ring-intake.md`.
2. Read `references/armv8-v9-neon-platform-model.md` and
   `references/arm-feature-policy.md`.
3. For performance decisions, read `references/neon-cost-model.md` and
   `references/neon-layout-and-permutation.md`.
4. For arithmetic kernels, read `references/neon-mulmod-patterns.md` and
   `references/neon-range-proof-notes.md`.
5. For transform choices, read
   `references/neon-transform-selection-for-new-rings.md`.
6. When the user wants Slothy, produce a clean kernel contract with instruction
   selection, layout, range contract, constant contract, memory contract, and
   reserved-register constraints. Read `references/slothy-handoff.md`, then
   hand off to `slothy-symbolic-asm-authoring`.
7. Use `references/case-studies/README.md` only for archetype examples.

## References to read first

- Always read `references/armv8-v9-neon-platform-model.md`.
- Then read `references/arm-feature-policy.md` to keep the target Neon-only.
- For most implementation tasks, also read `references/neon-cost-model.md`
  before proposing code structure.

## Validation expectations

Require proof of root/transform preconditions, lane range bounds,
representation-map correctness, constant-time memory and branch behavior, and
full-path benchmarks that include conversions, table access, target reduction,
and caller workload. Inspect generated assembly when correctness or timing
depends on exact instruction selection.
