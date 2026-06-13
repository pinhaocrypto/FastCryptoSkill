---
name: lattice-polymul-core
description: Operational engineering workflow for designing, implementing, or reviewing lattice polynomial multiplication for new polynomial rings and parameter sets, including ring intake, transform choice, coefficient-ring embedding, modular arithmetic, range proofs, and correctness/constant-time validation. Existing schemes are case studies only; the skill is intended for new polynomial rings and parameter sets.
---

# Lattice Polynomial Multiplication Core

## Trigger conditions

Use this skill when the user asks Codex to design, implement, optimize, or
review polynomial multiplication for lattice/PQC rings, especially for a new
ring, new modulus, new polynomial modulus, or new parameter set.

Use it for decisions involving NTTs, incomplete NTTs, coefficient switching,
auxiliary embeddings, Karatsuba/Toom/schoolbook/TMVP choices, modular
arithmetic, range proofs, or constant-time validation.

## Non-goals

- Do not make Kyber, Dilithium, NTRU, NTRU Prime, Saber, or any existing scheme
  the organizing structure.
- Do not provide platform-specific AArch64 Neon or Cortex-M4 tuning here; use a
  platform skill after the core algebraic decision is clear.
- Do not assume a transform or reduction strategy from a scheme name.

## Workflow

1. Read `references/new-ring-intake.md` first.
2. Classify the coefficient ring, polynomial modulus, operation shape, operand
   ranges, reuse model, platform, and constant-time requirements.
3. Read the smallest relevant reference set for the decision:
   `transform-decision-tree.md`, `polynomial-moduli-techniques.md`,
   `coefficient-ring-embedding.md`, `modular-arithmetic-model.md`,
   `vectorization-and-permutation-framework.md`, `range-proof-template.md`, or
   `correctness-and-constant-time.md`.
4. Treat `references/case-studies/README.md` only as an examples index.
5. Produce implementation guidance with explicit preconditions, range
   obligations, validation steps, and do-not-generalize warnings.

## References to read first

- Always start with `references/new-ring-intake.md`.
- For algorithm selection, read `references/transform-decision-tree.md` and
  `references/polynomial-moduli-techniques.md`.
- For coefficient-ring changes, read `references/coefficient-ring-embedding.md`.
- For arithmetic and proof obligations, read
  `references/modular-arithmetic-model.md` and
  `references/range-proof-template.md`.

## Validation expectations

Require a simple reference implementation or mathematical reference relation,
boundary-value tests, range proof, representation-map proof, and constant-time
review for secret-dependent data. Benchmarks must include conversions,
precomputation, target reduction, and caller workload where applicable.
