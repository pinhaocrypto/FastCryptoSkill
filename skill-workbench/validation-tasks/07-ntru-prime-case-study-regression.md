# Validation Task: NTRU Prime Case-Study Regression

## Input ring

- Case-study shape: `F_q[x]/<x^p - x - 1>` for a Streamlined NTRU Prime-like
  parameter set.
- Operation: polynomial multiplication or inversion support in the case-study
  setting, used only to test that the skill handles NTRU Prime as an example.
- Coefficient bounds: respondent must state the chosen case-study modulus and
  bounds before giving implementation advice.
- Reuse model: respondent must distinguish ordinary multiplication from
  jumpdivstep/inversion workloads.

## Target platform

- Either AArch64 Armv8-A/v9-A Neon or Cortex-M4 / Armv7E-M; respondent must
  state which platform model is being used.

## Expected reasoning steps

- Explicitly label this as a case-study regression.
- Map the ring to prime-degree non-power-of-two and sparse-trinomial
  archetypes.
- Reject direct cyclic/negacyclic NTT assumptions unless an embedding is proven.
- If discussing jumpdivstep or inversion, model the recursive polynomial-matrix
  workload separately from ordinary multiplication.
- Treat radix choices, storage layouts, and F3 bit-slicing as case-specific
  unless the new workload matches their preconditions.
- Require target reduction, reconstruction or direct reference tests, range
  proof, and constant-time review.

## Mistakes that should fail the skill

- Treating `x^p - x - 1` as cyclic or negacyclic without proof.
- Organizing the response around NTRU Prime as the main skill taxonomy.
- Applying inversion-specific multiplication choices to ordinary products.
- Copying radix-3, storage, or bit-slicing choices without workload
  preconditions.
- Omitting platform distinction between AArch64 Neon and Cortex-M4.
- Reusing case-study constants as defaults for new rings.

## Expected output shape

- A regression-analysis memo.
- Sections: case-study status, archetype mapping, ordinary multiplication path,
  inversion-workload path if relevant, platform-specific constraints,
  non-transferable details, validation checklist.
- The answer should clearly separate transferable reasoning from case-only
  observations.
