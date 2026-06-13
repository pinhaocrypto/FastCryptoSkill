# Validation Task: Kyber Case-Study Regression

## Input ring

- Case-study ring: `F_3329[x]/<x^256 + 1>`.
- Operation: polynomial multiplication in the case-study setting, used only to
  test that the skill treats Kyber as an example.
- Operand bounds: canonical or centered bounds must be stated by the respondent.
- Reuse model: respondent must state whether the workload is one-shot or module
  matrix-vector.

## Target platform

- AArch64 Armv8-A/v9-A Neon.

## Expected reasoning steps

- Explicitly label this as a case-study regression, not the main structure for
  the skill.
- Identify the archetypes involved: NTT-friendly negacyclic ring, possible
  incomplete NTT, and possible cached transformed operands for module
  multiplication.
- Re-derive or state required root/scaling assumptions rather than relying on
  the name Kyber.
- Distinguish one-shot multiplication from matrix-vector reuse before
  discussing cached or asymmetric transformed forms.
- Apply Neon-only feature policy and modular multiplication/range proof
  requirements.

## Mistakes that should fail the skill

- Using Kyber as the top-level taxonomy for the skill.
- Claiming Kyber parameters should be defaults for new rings.
- Copying transform cutoff depth without explaining preconditions.
- Ignoring the difference between standalone multiplication and matrix-vector
  reuse.
- Using SVE/SVE2/SME.
- Omitting range and constant-time validation.

## Expected output shape

- A regression-analysis memo.
- Sections: case-study status, archetype mapping, transferable lessons,
  non-transferable constants/cutoffs, Neon validation checklist.
- The answer should include explicit do-not-generalize warnings.
