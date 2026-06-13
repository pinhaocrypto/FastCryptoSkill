# Validation Task: Coefficient-Switching Design on Cortex-M4

## Input ring

- Native coefficient ring: `Z/(2^10)`.
- Polynomial ring: `(Z/(2^10))[x]/<x^192 - x^64 + 1>`.
- Operation: dense polynomial multiplication with final output modulo `2^10`
  in the native quotient.
- Operand bounds: unsigned coefficients in `[0, 1023]`.
- Candidate auxiliary modulus: designer may propose one or more odd NTT-friendly
  primes.

## Target platform

- Cortex-M4 / Armv7E-M.
- Scalar DSP-style implementation. No AArch64 Neon assumptions.

## Expected reasoning steps

- Use core intake to identify native power-of-two coefficient arithmetic and
  nonstandard polynomial modulus.
- Compute or bound worst-case product coefficients before native reduction.
- Determine whether exact reconstruction or bounded rounding is required for
  coefficient switching.
- Select auxiliary modulus or RNS capacity only after proving product bounds and
  required roots.
- Compare switched transform path against native direct/recursive arithmetic,
  including conversion, tables, reconstruction, target reduction, stack, and
  scratch.
- Require boundary tests that exercise reconstruction and final native reduction.

## Mistakes that should fail the skill

- Picking an auxiliary prime because it appears in an existing scheme.
- Ignoring product coefficient capacity before mapping back to `Z/(2^10)`.
- Treating conversion and reconstruction as free.
- Assuming odd-prime NTT is faster on Cortex-M4 without memory/cycle analysis.
- Failing to derive reduction for `x^192 - x^64 + 1`.
- Returning an answer structured around Saber or NTRU rather than the target
  ring.

## Expected output shape

- A coefficient-switching feasibility report.
- Sections: native target semantics, product bound, auxiliary modulus/RNS
  criteria, candidate switched pipeline, native fallback, M4 memory/cost model,
  validation and rejection criteria.
- It is acceptable to reject coefficient switching if evidence is insufficient.
