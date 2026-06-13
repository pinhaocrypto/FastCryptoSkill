# Validation Task: New Prime-Degree Non-Power-of-Two Ring on AArch64 Neon

## Input ring

- Coefficient ring: `F_7681`.
- Polynomial ring: `F_7681[x]/<x^509 - x - 1>`.
- Operation: dense polynomial multiplication with exact output in the target
  quotient.
- Operand bounds: canonical coefficients in `[0, 7680]`.
- Reuse model: one-shot multiplication.

## Target platform

- AArch64 Armv8-A or Armv9-A Advanced SIMD / Neon.
- Neon-only target. Do not use SVE, SVE2, or SME.

## Expected reasoning steps

- Use core intake to classify the modulus as prime-degree, non-power-of-two,
  sparse non-binomial.
- Reject direct native power-of-two NTT unless an explicit embedding or
  auxiliary modulus is derived.
- Compare direct schoolbook/Karatsuba/Toom, mixed-radix auxiliary transform,
  Rader-style approaches, coefficient switching, and polynomial CRT embedding.
- For any auxiliary polynomial modulus, require injectivity, reconstruction, and
  final target reduction proof.
- For Neon, price table layout, shuffles, zero padding, reconstruction memory
  passes, and modular multiplication cost.
- Require direct-reference multiplication tests over boundary coefficients.

## Mistakes that should fail the skill

- Treating `x^509 - x - 1` as if it were cyclic or negacyclic.
- Reusing the `x^761 - x - 1` case-study auxiliary lengths or constants.
- Choosing Rader solely because `509` is prime.
- Omitting target reduction from the benchmark model.
- Ignoring reconstruction proof for an auxiliary domain.
- Organizing the answer around NTRU Prime instead of the new ring shape.

## Expected output shape

- A decision report with at least two viable implementation families compared.
- Sections: modulus classification, rejected direct NTT path, candidate
  embeddings/decompositions, Neon cost risks, correctness proof obligations,
  validation plan.
- The final recommendation may be conditional if root or benchmark facts remain
  to be checked.
