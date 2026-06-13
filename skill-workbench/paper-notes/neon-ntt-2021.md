# Paper Note: Neon NTT

Source id: `neon-ntt-2021`

Source file: `../sources/NeonNTT-2021-986.pdf`

Authors: Hanno Becker, Vincent Hwang, Matthias J. Kannwischer, Bo-Yin Yang, Shang-Yi Yang

Year: 2021

## Role

Primary source for Armv8-A Neon implementation techniques for NTT-based polynomial multiplication. Use it as direct evidence for Neon modular arithmetic sequences, radix-2 butterfly scheduling, asymmetric multiplication for cached incomplete NTTs, and benchmark methodology on Cortex-A72 and Apple M1. Treat Kyber, Dilithium, and Saber as case studies only.

## What this source is good for

- Engineering Neon-friendly modular multiplication from Barrett and Montgomery arithmetic.
- Understanding when one-known-factor multiplication can use a shorter sequence than two-unknown-factor multiplication.
- Designing radix-2 NTT/iNTT butterflies around vector-register permutation costs.
- Studying multi-layer butterfly interleaving on Cortex-A72.
- Applying asymmetric multiplication when incomplete NTT outputs are cached for matrix-vector products.
- Comparing NTT and Toom-Cook/Karatsuba approaches on Armv8-A for specific workloads.

## Rings / operations covered

- Case-study Kyber ring: `F_3329[x]/<x^256 + 1>`.
- Case-study Dilithium ring: `F_8380417[x]/<x^256 + 1>`.
- Case-study Saber ring: `Z_2^13[x]/<x^256 + 1>`, handled through an NTT-friendly switched modulus following prior work.
- Core operations: NTT, iNTT, base multiplication, matrix-vector multiplication, and polynomial inner products.
- Workload shapes include module matrix-vector products `(l x l) * (l x 1)` and vector inner products.
- Incomplete NTT products appear as products in factors of the form `F[x]/<x^d - c zeta^i>`.

## Transform or decomposition techniques

- Radix-2 Cooley-Tukey butterflies for forward NTT.
- Gentleman-Sande butterflies for inverse NTT.
- Incomplete NTTs for Kyber and Saber.
- Complete NTT for Dilithium.
- CT/GS scheduling with merged powers of two and twiddle constants.
- Multi-layer butterflies to reduce memory traffic.
- Four-layer 32-bit CT butterflies distributed over 16 SIMD registers for Cortex-A72.
- Asymmetric multiplication for products in `F[x]/<x^k - omega>` by expanding one cached operand to include scaled wraparound coefficients.
- 32-bit NTT for Saber to avoid the overhead of two 16-bit NTTs plus CRT in the evaluated Armv8-A setting.

## Modular arithmetic techniques

- Integer approximations define signed/unsigned representatives and generalized modular reductions.
- Barrett reduction approximates division by the modulus with a precomputed reciprocal and bit shifts.
- Barrett multiplication extends Barrett reduction to one-known-factor modular multiplication by precomputing an approximation of `bR/N`.
- Barrett multiplication is related to negative Montgomery multiplication; the paper uses this relation to justify the construction.
- Neon Barrett multiplication can be implemented with `mul`, `sqrdmulh`, and `mls` when one factor is known.
- Neon Barrett reduction uses `sqdmulh`, rounded shift, and `mls`.
- Montgomery multiplication via doubling maps to fixed-point Neon operations and halving subtraction.
- Montgomery multiplication via rounding can use multiply-high-accumulate-with-rounding where available, but has parity/scaling constraints.
- Long-arithmetic Montgomery multiplication uses `smull`, `smull2`, `uzp1`, `mul`, `smlal`, `smlal2`, and `uzp2`, and is useful when accumulating several products before reduction.

## Platform-specific implementation details

- Main target: Arm Cortex-A72 on Raspberry Pi 4 Model B, 1.5 GHz.
- Secondary target: Apple M1 Firestorm core.
- Cortex-A72 has a triple-issue out-of-order pipeline with separate FP/ASIMD pipelines `F0` and `F1`.
- On Cortex-A72, `mul`, `mls`, and `sqrdmulh` can only issue to `F0`, while `add` and `sub` can issue to `F0` or `F1`; instruction interleaving tries to keep add/sub work off the bottleneck pipeline.
- Cortex-A72 benchmarks use PMU cycle counter, SUPERCOP for full schemes, `gcc 10.3.0`, and `-O3`.
- Apple M1 benchmarks use `m1cycles.c`, `clang 12.0.5`, and `-O3`; small functions are measured by many iterations due to cycle-counter overhead.
- Apple M1 uses a Keccak implementation with Apple M1 SHA-3 instructions; Cortex-A72 uses a Neon SHA-3/SHAKE implementation from related work.

## Data layout / vectorization details

- Neon SIMD registers are 16 bytes; butterflies whose inputs are farther apart than one SIMD register avoid intra-register permutation.
- For 32-bit NTTs of degree-255 polynomials, permutation pressure starts after the fifth layer; for 16-bit Kyber NTTs, after the fourth layer.
- `ld1` loads consecutive data; `ld2`, `ld3`, `ld4` load interleaved structures; matching `st*` stores can cancel earlier transpositions.
- `trn1` and `trn2` split even/odd lanes across registers and are used to prepare bottom layers.
- Dilithium uses CT for NTT and GS for iNTT, with register transposition and interleaved loads/stores around lower layers.
- Kyber uses CT for NTT and GS for iNTT, with `ld4` and `trn1/trn2` for bottom layers.
- Saber uses 32-bit NTTs in this implementation; the inverse maps through `x^256 - 1` before returning to `x^256 + 1`.
- Asymmetric multiplication caches `NTT_heavy(s)`, which stores both `s` and scaled wraparound values, reducing repeated base-multiplication work in matrix-vector products.
- Better accumulation postpones Montgomery reduction until after corresponding products are accumulated in wider lanes.

## Coefficient range assumptions

- Barrett reduction assumes the input to be reduced is bounded relative to radix `R`; the paper gives a representative bound below `3N/2` under its conditions.
- Barrett multiplication assumes the known factor has suitable precomputed constants and produces a small representative when modulus and radix bounds hold.
- Montgomery multiplication via doubling assumes representatives bounded by the machine radix.
- Montgomery multiplication via rounding assumes one input is odd and inputs are below `R/2`; it may compute a scaled representative.
- Long-arithmetic Montgomery supports accumulation before reduction, but the accumulation depth must be bounded by lane width and product ranges.
- Future use on new rings must redo all bounds for modulus size, lane width, transform depth, twiddle multiplication, and accumulation schedule.

## Benchmark methodology

- Cortex-A72 individual functions: median cycle count over 10000 executions.
- Apple M1 individual functions: average cycle count over 10000 executions.
- Full Kyber/Saber schemes: 10000 executions.
- Full Dilithium schemes: 100000 executions on Cortex-A72 and 1000000 on Apple M1.
- Reported units include NTT, `NTT_heavy`, base multiplication, iNTT, matrix-vector multiplication, inner product, and full keygen/encap/decap or keygen/sign/verify.
- Full-scheme measurements include hash implementation choices, so arithmetic improvements are not directly isolated in those totals.
- Some related-work numbers are re-benchmarked by the authors, not copied from prior papers.

## Generalizable rule candidates

- Candidate: when one factor is known at compile time or precompute time, evaluate Barrett multiplication before Montgomery multiplication on Neon-like ISAs with rounded doubling high multiply.
- Candidate: distinguish one-known-factor, two-unknown-factor, and accumulated-product modular multiplication in the cost model.
- Candidate: for matrix-vector products with repeated use of one operand, cache more than the NTT output if wraparound scaling can be precomputed.
- Candidate: choose NTT layer grouping based on register count, SIMD lane width, and where intra-register permutations begin.
- Candidate: on out-of-order cores, schedule butterfly arithmetic by execution-port pressure, not just instruction count.
- Candidate: include load/store and permutation cost when comparing 16-bit NTT plus CRT against 32-bit NTT.
- Candidate: for new rings, decide whether incomplete NTT base rings permit asymmetric multiplication before designing base multiplication routines.
- Candidate: benchmark modular arithmetic sequences in the surrounding butterfly schedule, because standalone instruction counts can mislead.

## Case-study-only observations

- Kyber and Dilithium use specification-defined NTT structures; those should not define the final skill scope.
- Saber benefits from 32-bit NTTs over the evaluated Armv8-A platforms, but this is platform- and modulus-switching-specific.
- Kyber/Saber matrix-vector products benefit from `NTT_heavy` reuse and asymmetric multiplication in this paper's workload.
- Dilithium lacks the same incomplete-NTT caching opportunity identified for Kyber/Saber.
- The reported full-scheme gains depend on the specific parameter sets, hash routines, and implementation baselines.

## Do-not-generalize warnings

- Do not assume Armv8-A Neon results transfer to Armv7-A Neon, SVE/SVE2, AVX2, or Cortex-M without rechecking instructions and pipeline behavior.
- Do not assume 32-bit NTT is always better than 16-bit NTT plus CRT; the paper notes this for its Saber/Armv8-A context.
- Do not apply Barrett multiplication where both factors are unknown unless the needed precomputation or variant is available.
- Do not use Montgomery rounding variants unless parity and scaling conditions are explicitly satisfied.
- Do not assume compiler-generated intrinsics will preserve the intended schedule for port balancing.
- Do not use full-scheme benchmark numbers as pure polynomial-multiplication measurements.
- Do not make Kyber, Dilithium, or Saber the main target of future skills; use them as examples.

## Missing details / papers or repos to inspect

- Implementation repository: `https://github.com/neon-ntt/neon-ntt`.
- Nguyen-Gaj 2021 for prior Armv8-A Kyber/Saber baselines and Apple M1 cycle harness.
- Sanal et al. 2021 for Armv8-A Kyber comparison.
- Seiler 2018 for signed Montgomery multiplication in AVX2 NTTs.
- CHK+21 for Saber/NTRU NTT-unfriendly-ring techniques and accumulation ideas.
- ACC+21 for NTRU Prime and related Cortex-M4 NTT approaches.
- ARM Cortex-A72 software optimization guide for pipeline/port behavior.
- Verify exact modulus-switching parameters for Saber from the implementation or cited prior work before reusing the pattern.

## Candidate target skill references

- `core-references/neon-barrett-multiplication.md`
- `core-references/montgomery-sequence-selection.md`
- `core-references/ntt-butterfly-scheduling.md`
- `core-references/incomplete-ntt-asymmetric-multiplication.md`
- `core-references/vector-load-store-layout.md`
- `core-references/accumulated-base-multiplication.md`
- `platform-references/aarch64-neon.md`
- `platform-references/cortex-a72-scheduling.md`
- `platform-references/apple-m1-benchmarking.md`
- `validation-tasks/modular-multiply-bound-check.md`
- `validation-tasks/ntt-layout-cost-model.md`
- `validation-tasks/matrix-vector-caching-decision.md`
