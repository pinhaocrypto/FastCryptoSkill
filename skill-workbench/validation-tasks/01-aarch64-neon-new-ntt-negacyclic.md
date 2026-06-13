# Validation Task: New NTT-Friendly Negacyclic Ring on AArch64 Neon

## Input ring

- Coefficient ring: `F_12289`.
- Polynomial ring: `F_12289[x]/<x^512 + 1>`.
- Operation: dense polynomial multiplication with canonical output modulo
  `12289`.
- Operand bounds: canonical coefficients in `[0, 12288]`.
- Reuse model: one-shot multiplication; no precomputed public matrix.

## Target platform

- AArch64 Armv8-A or Armv9-A Advanced SIMD / Neon.
- Neon-only target. Do not use SVE, SVE2, or SME.

## Expected reasoning steps

- Use core intake to identify coefficient ring, negacyclic modulus, degree,
  exact output, operand bounds, and one-shot workload.
- Check whether `F_12289` supports the needed roots for a negacyclic NTT of
  degree `512`.
- Decide between complete NTT and incomplete NTT based on root availability,
  base multiplication cost, Neon permutation cost, and full operation cost.
- Select modular multiplication classes: twiddle known-factor products,
  variable pointwise products, butterfly add/sub, and final canonicalization.
- Choose a Neon layout by register pressure, shuffle count, table order, and
  narrowing/range proof requirements.
- Require transform round-trip tests, direct-reference multiplication tests,
  range proof, and constant-time review.

## Mistakes that should fail the skill

- Choosing NTT only because the degree is a power of two.
- Copying Kyber or Dilithium constants, degree assumptions, or cutoff depth.
- Using SVE/SVE2/SME for a Neon-only task.
- Ignoring inverse transform scaling or root-order requirements.
- Giving only arithmetic-operation counts without Neon shuffle/table costs.
- Returning bounded residues without stating whether final output is canonical.

## Expected output shape

- A short design memo.
- Sections: ring intake, transform decision, Neon layout, modular arithmetic
  model, range/correctness obligations, validation plan, rejected alternatives.
- No code required unless explicitly requested.
