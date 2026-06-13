# Ring Profile, Operation DAG, and Kernel Plan

Use this reference before asking `aarch64-neon-lattice-polymul` for instruction
selection or `slothy-symbolic-asm-authoring` for symbolic assembly.

## Rule: Produce three intermediate artifacts before assembly

### When to use

Use for NTRU+, HAETAE, derived NTRU-like schemes, and derived Dilithium-like
schemes when the user wants optimized kernels or Slothy-ready symbolic
assembly.

### Preconditions

- Scheme family and variant are identified.
- Current spec/repo facts are available or the missing facts are listed.

### Artifact pattern

Produce these in order:

- `ring-profile.yml`: scheme, parameter set, ring, hot operations, target, and
  validation sources.
- `operation-dag.yml`: one hot operation or kernel family decomposed into math
  contract, dependencies, dataflow, constants, memory, and forbidden changes.
- `assembly-kernel-plan.yml`: one candidate micro-kernel with instruction
  selection, symbolic register classes, physical-register policy, Slothy region,
  contracts, outputs, and validation.

Use these templates:

- `assets/ring-profile-template.yml`
- `assets/operation-dag-template.yml`
- `assets/assembly-kernel-plan-template.yml`

### Range/correctness requirements

- The ring profile must include coefficient bounds and output conventions.
- The operation DAG must preserve representative convention, zeta order, memory
  order, and secret-independent behavior.
- The assembly kernel plan must not change instruction selection after the
  platform skill fixes it.

### Validation checklist

- Confirm current specification and repository commit.
- Confirm reference C and test/KAT paths.
- Confirm coefficient bounds before and after each operation.
- Confirm forbidden changes are explicit.
- Confirm kernel plan has live-ins, live-outs, reserved registers, and Slothy
  workflow.

### Common mistakes

- Jumping directly from scheme name to assembly.
- Treating paper parameters as current implementation facts.
- Producing one giant operation DAG for an entire scheme.
- Leaving memory and constant contracts implicit.

## Rule: NTRU+ ring-profile focus

### When to use

Use for concrete NTRU+ parameter sets.

### Preconditions

- NTRU+ spec/repo version and parameter set are known.

### Artifact pattern

The ring profile must fill:

- `scheme_id: ntruplus`.
- `variant_family: ntru-like`.
- `q`, `q_bits`, `polynomial_modulus`, `degree`, `modulus_shape`.
- `transform_length`, `roots_of_unity`, `coefficient_representation`.
- Hot operations including `poly_mul`, `ntt`, `intt`, `pointwise_mul`, and
  encoding/decoding-related arithmetic when applicable.

### Range/correctness requirements

- Do not assume classic NTRU, NTRU Prime, or NTTRU ring shape.
- Confirm NTT-friendliness from current source.

### Validation checklist

- Check current NTRU+ repo commit.
- Check current NTRU+ tables/constants.
- Check reference multiplication.
- Check KAT path.

### Common mistakes

- Hard-coding paper example parameters before checking current source.
- Assuming all NTRU-like rings are cyclic or prime-degree.

## Rule: HAETAE ring-profile focus

### When to use

Use for concrete HAETAE parameter sets.

### Preconditions

- HAETAE spec/repo version and parameter set are known.

### Artifact pattern

The ring profile must fill:

- `scheme_id: haetae`.
- `variant_family: dilithium-like`.
- Ring, `q`, degree, polynomial modulus, NTT condition, coefficient storage,
  arithmetic width.
- Module dimensions `k`, `l`.
- Hot operations including `ntt`, `intt`, `matrix_vector_mul`,
  `challenge_mul`, decomposition arithmetic, and verification products.

### Range/correctness requirements

- Do not assume Dilithium `q`, tables, decomposition constants, packing, or
  rejection behavior.
- Track decomposition arithmetic separately from NTT arithmetic.

### Validation checklist

- Check current HAETAE repo commit.
- Check current parameter-set dimensions.
- Check NTT tables and decomposition constants.
- Check KAT path.

### Common mistakes

- Treating HAETAE as Dilithium.
- Assuming 16-bit storage implies 16-bit arithmetic is sufficient.

## Rule: Slothy handoff gate

### When to use

Use before invoking `slothy-symbolic-asm-authoring`.

### Preconditions

- `ring-profile.yml`, `operation-dag.yml`, and `assembly-kernel-plan.yml` exist
  or their contents are explicitly provided.

### Artifact pattern

The assembly kernel plan must identify:

- Fixed instruction selection.
- Symbolic vector and GPR naming.
- ABI inputs/outputs.
- Reserved physical registers.
- Start/end Slothy region labels.
- Live-ins/live-outs.
- Expected instruction count and selected Slothy workflow.
- Expected symbolic source, driver, tests, and report paths.

### Range/correctness requirements

- Handoff must preserve range, constant, memory, and constant-time contracts.
- Slothy symbolic authoring must not change high-level algorithm or
  instruction selection.

### Validation checklist

- Confirm all contracts are non-empty.
- Confirm region size matches selected workflow.
- Confirm no final manual scheduling has been requested.

### Common mistakes

- Sending only a function name to the Slothy skill.
- Omitting live-outs and expecting Slothy to infer API behavior.
- Leaving reserved-register policy implicit.
