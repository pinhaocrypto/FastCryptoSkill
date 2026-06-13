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
2. Read the family reference first:
   `references/families/ntru-like.md` for NTRU+ or derived NTRU-like schemes,
   and `references/families/dilithium-like.md` for HAETAE or derived
   Dilithium-like schemes.
3. Read the variant reference when applicable:
   `references/variants/ntruplus.md` or `references/variants/haetae.md`.
4. Read the roadmap reference when applicable:
   `references/roadmaps/ntruplus-kernel-roadmap.md` or
   `references/roadmaps/haetae-kernel-roadmap.md`.
5. Read `references/ring-profile-operation-dag-kernel-plan.md`.
6. Extract the ring profile: coefficient ring, polynomial modulus, dimensions,
   operand ranges, and output conventions.
7. Build the operation DAG: NTTs, pointwise products, matrix-vector products,
   challenge products, verification products, or NTRU-like multiplication.
8. Create an assembly kernel plan before any platform assembly work.
9. Select which operations need core polynomial-multiplication reasoning and
   route those to `lattice-polymul-core`.
10. Select target platform routes, such as `aarch64-neon-lattice-polymul`.
11. If the user wants Slothy, stop at an instruction-selection-level kernel
   contract and hand off to `slothy-symbolic-asm-authoring`.
12. After each major output, apply
   `references/review-gates/slothy-scheme-review-gates.md`.

## References to read first

- For NTRU+ or NTRU-like work, read
  `references/families/ntru-like.md`, then
  `references/variants/ntruplus.md` and
  `references/roadmaps/ntruplus-kernel-roadmap.md` when the concrete scheme is
  NTRU+.
- For HAETAE or Dilithium-like work, read
  `references/families/dilithium-like.md`, then
  `references/variants/haetae.md` and
  `references/roadmaps/haetae-kernel-roadmap.md` when the concrete scheme is
  HAETAE.
- For completely new ring details, read
  `../lattice-polymul-core/references/new-ring-intake.md`.
- For AArch64 Neon implementation planning, read
  `../aarch64-neon-lattice-polymul/references/armv8-v9-neon-platform-model.md`.
- For intermediate artifacts, use:
  `assets/ring-profile-template.yml`,
  `assets/operation-dag-template.yml`, and
  `assets/assembly-kernel-plan-template.yml`.
- For reusable prompt shapes, read
  `references/prompts/slothy-skill-implementation-prompts.md`.
- For review gates, read
  `references/review-gates/slothy-scheme-review-gates.md`.

## Validation expectations

Produce a scheme-aware plan with explicit ring profile, operation DAG, target
platform route, kernel boundaries, range/correctness obligations, and
case-study-only warnings. Do not treat NTRU+, HAETAE, or their relatives as
permission to skip ring-specific validation.
