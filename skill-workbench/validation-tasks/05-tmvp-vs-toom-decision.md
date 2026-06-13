# Validation Task: TMVP-vs-Toom Decision

## Input ring

- Coefficient ring: `F_3329`.
- Polynomial ring: `F_3329[x]/<x^192 + 1>`.
- Operation: multiply many independent short blocks of length `48` that arise
  as leaf products inside a larger decomposition.
- Operand bounds: centered coefficients in `[-1664, 1664]`.
- Reuse model: one operand is public and reused across `64` products; the other
  operand varies.

## Target platform

- Compare two target profiles:
  - AArch64 Armv8-A/v9-A Neon.
  - Cortex-M4 / Armv7E-M.

## Expected reasoning steps

- Use core intake to identify this as a short leaf-kernel and repeated-operand
  workload, not a full-ring NTT decision.
- Compare Toeplitz/TMVP and Toom-Cook in caller context, including reuse,
  accumulation depth, modular reduction, memory layout, and precomputation.
- For AArch64 Neon, check whether vector-by-scalar or broadcast-style patterns
  make TMVP attractive and account for layout/permutation costs.
- For Cortex-M4, check whether TMVP table/storage overhead beats scalar Toom or
  schoolbook with fixed public operand reuse.
- Require range proof for dot-product accumulation and Toom interpolation
  growth.
- Require full caller benchmark shape, not isolated leaf multiplication only.

## Mistakes that should fail the skill

- Choosing TMVP solely because one operand is reused.
- Choosing Toom solely by multiplication count.
- Ignoring dot-product accumulation ranges.
- Ignoring Toom interpolation coefficient growth.
- Applying Neon vector-by-scalar logic to Cortex-M4.
- Benchmarking one isolated block and ignoring precomputation amortization over
  `64` products.

## Expected output shape

- A comparative decision table plus recommendation.
- Sections: workload intake, TMVP model, Toom model, AArch64 Neon decision,
  Cortex-M4 decision, range proof obligations, benchmark plan.
- The recommendation may differ by platform.
