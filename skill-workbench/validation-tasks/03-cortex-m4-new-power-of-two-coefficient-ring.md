# Validation Task: New Power-of-Two Coefficient Modulus Ring on Cortex-M4

## Input ring

- Coefficient ring: `Z/(2^12)`.
- Polynomial ring: `(Z/(2^12))[x]/<x^256 + 1>`.
- Operation: dense polynomial multiplication with output reduced modulo
  `2^12` and `x^256 + 1`.
- Operand bounds: unsigned coefficients in `[0, 4095]`.
- Reuse model: one-shot multiplication.

## Target platform

- Cortex-M4 / Armv7E-M.
- Scalar DSP-style implementation. Do not import AArch64 Neon lane-layout rules.

## Expected reasoning steps

- Use core intake to identify the coefficient ring as a native power-of-two
  modulus and the polynomial modulus as negacyclic.
- Compare native schoolbook/Karatsuba/Toom and possible coefficient switching
  before proposing an NTT.
- Treat truncation modulo `2^12` as valid only if C integer behavior and output
  convention are explicit.
- Account for 32-bit and 64-bit intermediate ranges in scalar products and
  accumulations.
- Account for stack, scratch, flash tables, and code size.
- Require reference multiplication modulo `2^12`, worst-case coefficient tests,
  and constant-time branch/memory review.

## Mistakes that should fail the skill

- Assuming a power-of-two coefficient ring has useful NTT roots.
- Switching to an odd NTT modulus without proving capacity and conversion cost.
- Relying on signed C overflow for modulo `2^12` behavior.
- Importing Neon vector-lane layout or shuffle guidance.
- Ignoring stack and table footprint.
- Treating Saber as the main structure rather than a case-study example.

## Expected output shape

- An embedded design memo.
- Sections: native ring semantics, native algorithm candidates, coefficient
  switching comparison, M4 arithmetic/range model, memory budget, validation
  checklist.
- No assembly required.
