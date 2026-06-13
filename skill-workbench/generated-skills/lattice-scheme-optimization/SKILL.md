---
name: lattice-scheme-optimization
description: Route and plan lattice scheme optimization work for NTRU+, HAETAE, derived NTRU-like schemes, and derived Dilithium-like schemes. Use this skill to turn scheme context into ring profiles, operation DAGs, and kernel plans before platform-specific implementation. Existing schemes are case studies and routing context; completely new rings without scheme context should use lattice-polymul-core.
---

# Lattice Scheme Optimization

## Trigger conditions

Use this skill for:

- NTRU+.
- HAETAE.
- Derived NTRU-like schemes.
- Derived Dilithium-like schemes.
- Scheme-aware optimization planning that needs ring profiles, operation DAGs,
  or kernel plans before platform implementation.

## Non-goals

- Do not use this skill for completely new rings with no scheme context; use
  `lattice-polymul-core`.
- Do not use this skill for NTTRU; it is out of scope for now.
- Do not write final hand-scheduled assembly here.
- Do not choose physical-register assembly scheduling here; hand off to
  `slothy-symbolic-asm-authoring` after kernel planning when the user wants
  Slothy.

## Workflow

1. Identify the scheme context and confirm it is NTRU+, HAETAE, derived
   NTRU-like, or derived Dilithium-like.
2. Extract the ring profile: coefficient ring, polynomial modulus, dimensions,
   operand ranges, and output conventions.
3. Build the operation DAG: NTTs, pointwise products, matrix-vector products,
   challenge products, verification products, or NTRU-like multiplication.
4. Select which operations need core polynomial-multiplication reasoning and
   route those to `lattice-polymul-core`.
5. Select target platform routes, such as `aarch64-neon-lattice-polymul`.
6. If the user wants Slothy, stop at an instruction-selection-level kernel
   contract and hand off to `slothy-symbolic-asm-authoring`.

## References to read first

- For completely new ring details, read
  `../lattice-polymul-core/references/new-ring-intake.md`.
- For AArch64 Neon implementation planning, read
  `../aarch64-neon-lattice-polymul/references/armv8-v9-neon-platform-model.md`.

## Validation expectations

Produce a scheme-aware plan with explicit ring profile, operation DAG, target
platform route, kernel boundaries, range/correctness obligations, and
case-study-only warnings. Do not treat NTRU+, HAETAE, or their relatives as
permission to skip ring-specific validation.
