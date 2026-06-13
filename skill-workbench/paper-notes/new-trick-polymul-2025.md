# Paper Note: A New Trick for Polynomial Multiplication

Source id: `new-trick-polymul-2025`

Source file: `../sources/NewTrickforPolyMul.pdf`

Authors: Chun-Ming Chiu, Bo-Yin Yang, Bow-Yaw Wang

Year: 2025

## Role

Primary source for an unorthodox CRT/NTT polynomial multiplication strategy using a polynomial modulus with a monomial factor. Use it as evidence for the described algorithm, ARM Neon implementation choices, range-verification concerns, and CryptoLine proof workflow. Treat NTRU Prime only as the case study.

## What this source is good for

- Studying how to choose a transform-friendly auxiliary modulus when the target ring is not directly NTT-friendly.
- Understanding a CRT split between a cyclic main part and a nilpotent low part.
- Extracting implementation patterns for zero-padded inputs, time-shift/twisting tricks, early dropping, and inverse-CRT store merging.
- Seeing how base-case weighted convolutions can be implemented with a mix of 2-NTT and Karatsuba/TMVP depending on whether the weight has a square root.
- Studying how aggressive lazy reduction requires formal range and functional verification.
- Using CryptoLine as an example workflow for verifying optimized SIMD polynomial multiplication code.

## Rings / operations covered

- Case-study target ring: `Z_4591[x]/<x^761 - x - 1>`.
- Case-study operation: big-by-big polynomial multiplication with both inputs in centered range `[-2295, 2295]`.
- Auxiliary CRT modulus: `Q(x) = (x^1440 - 1) x^81`.
- Main part: multiplication modulo `x^1440 - 1`.
- Low part: multiplication modulo `x^81`.
- Main transform view: `Z_q[x,t]/<x^16 - t, t^90 - 1> ~= Z_q[x]/<x^1440 - 1>`.
- Main base cases: 90 weighted convolutions in rings of the form `Z_q[x]/<x^16 - omega_90^i>`.
- Low transform view: multiply degree-79 inputs via `Z_q[x]/<x^160 - 1>`, then discard terms of degree at least 81 and add the degree-80 contribution.
- Final reduction: reduce the reconstructed length-1521 product modulo `x^761 - x - 1`, scale by the inverse of the accumulated transform factor, then freeze into `[-2295, 2295]`.

## Transform or decomposition techniques

- CRT over coprime polynomial factors `(x^1440 - 1)` and `x^81`.
- Incomplete NTT with block size 16 and transform size 90 for the main part.
- Good-Thomas decomposition of the 90-NTT into 10-NTTs and 9-NTTs.
- Good-Thomas decomposition of 10-NTTs into `(5 x 2)` NTTs.
- Radix-3 and radix-5 Rader-derived butterflies used as basic building blocks.
- Inverse NTT performed as NTT with inverse root and coefficient rearrangement.
- Low-part 10-NTT for length-160 cyclic multiplication, followed by truncation modulo `x^81`.
- Base-case size-16 weighted convolution.
- If the weight has a square root, reduce the size-16 weighted convolution by a 2-NTT into two size-8 TMVPs.
- If the weight lacks a square root, fall back to Karatsuba, giving three size-8 TMVPs.
- Time-shift property of DFT/NTT used to move zero runs or discarded outputs to locations that simplify butterflies.
- Early dropping in inverse low-part transform when only the first 81 coefficients are needed.

## Modular arithmetic techniques

- Lazy modular reductions: coefficients need only remain small enough to avoid overflow until final freezing.
- Subtractive Montgomery and signed Barrett are reviewed as context.
- Barrett multiplication is used heavily because Neon provides high-half rounded multiply patterns.
- Crude Barrett reduction for `q = 4591` approximates division by `q` using division by `4096` and truncation toward zero.
- Crude Barrett uses `sshr`, `cmlt`, `sub`, and `mls`; it has a wider output range than standard Barrett but can reduce multiplier-pipeline pressure.
- Narrowing Barrett reduction/multiplication reduces 32-bit intermediate lanes into 16-bit output lanes.
- Narrowing variants use 32-bit `sqrdmulh` for the quotient estimate, `uzp1` to gather low halves, then 16-bit `mls`/`mul` for the remaining work.
- Shift-based multiply-by-small-constant optimizations are used cautiously; the paper explicitly warns that multiply-by-4 edges in the radix-5 butterfly cannot always be implemented as a raw left shift without overflow.

## Platform-specific implementation details

- Target implementation uses C++ ARM Neon intrinsics.
- Benchmarked platforms are Raspberry Pi 3, Pi 4, and Pi 5 with Cortex-A53, Cortex-A72, and Cortex-A76.
- Compilation for performance uses `gcc 12.2.0` with `-O3`.
- Verification uses assembly generated from the C++ implementation.
- Direct CryptoLine verification was feasible for `-O1` assembly, while `-O3` assembly was handled by equivalence checking against the verified `-O1` model.
- Neon register granularity matters: 8 signed 16-bit coefficients are manipulated together, creating special cases for overlaps, leftovers, and scalar cleanup.
- Base-case polynomial length 16 is chosen partly because it fits naturally in two Neon registers.
- Pipeline pressure matters for choosing between standard and crude Barrett reduction.

## Data layout / vectorization details

- Inputs are arrays of 761 coefficients; the full unreduced product is represented as 1521 coefficients.
- Main part groups coefficients into 90 blocks of 16 coefficients.
- The 90 blocks are arranged as a `10 x 9` Good-Thomas layout.
- Because the original input length is 761, only the first 48 of the 90 length-16 blocks are nonzero after zero padding.
- Column-wise 10-NTT is placed first because it exploits the zero inputs better than row-wise 9-NTT.
- Zero patterns differ by column, so the implementation uses cyclic shifts and twisting factors to reduce many patterns to two specialized 10-NTT designs.
- Low-part forward transform shifts zero runs to reuse the same 5-zero 10-NTT design as the main part.
- Some postprocessing or preprocessing twists are moved into base-case convolution and narrowing steps.
- Inverse CRT is merged into inverse-transform stores: main and low coefficients are written directly into the final full-product positions, with low coefficients subtracted from the high wraparound segment.
- This CRT/store merging saves a separate pass of vector loads and stores, but creates special-case index handling that must be verified.

## Coefficient range assumptions

- Inputs are centered representatives with coefficients in `[-2295, 2295]`.
- Final output is verified to be congruent to the product modulo `x^761 - x - 1` and to have coefficients in `[-2295, 2295]`.
- Main transform equations carry scale factors such as `8`, base multiplication yields `64`, and inverse stages produce a `170 AB` congruence before final scaling/freezing.
- Crude Barrett reduction for signed 16-bit inputs has a modeled/tightly checked output bound `[-4096, 4096]`, while standard Barrett is noted as giving a tighter bound in this context.
- Narrowing Barrett variants require 32-bit input lanes within `[-2^31, 2^31 - 1]` and output representatives bounded by `[-q, q]`.
- Low-part skipped reductions are justified only because later 32-bit base-case arithmetic can absorb the larger range or perform a context-specific reduction.
- The paper’s verification relies on CryptoLine safety checks for absence of unexpected overflow; future reuse requires comparable range proofs.

## Benchmark methodology

- Main performance metric is CPU cycles for multiplication in `Z_q[x]/<x^761 - x - 1>`.
- Compared against Hwang 2024 state of the art.
- Platforms: Cortex-A53, Cortex-A72, Cortex-A76.
- Toolchain: `gcc 12.2.0`, `-O3`.
- Reported cycle counts: 39018 on Cortex-A53, 26772 on Cortex-A72, and 21165 on Cortex-A76.
- The paper reports speedups from 1.19x to 1.30x over the comparison implementation.
- Subroutine breakdown on Cortex-A72 identifies `mainmul` as the dominant cost and `basemul__main` as a large bottleneck.
- Verification timing is reported separately for safety, range assertions/specifications, algebraic assertions/specifications, and `-O3`/`-O1` equivalence.

## Generalizable rule candidates

- Candidate: for a non-NTT-friendly target modulus, consider an auxiliary CRT modulus `(x^nmain - 1) x^nlow` when a low-degree nilpotent factor gives an easy reconstruction path.
- Candidate: choose `nmain`, `nlow`, and base-case degree jointly with transform roots, vector register width, target product degree, and data-movement cost.
- Candidate: look for inverse CRT formulas that can be merged into stores from inverse transform layers.
- Candidate: exploit known zero padding by choosing transform layer order and using time shifts to concentrate zeros in butterfly-friendly positions.
- Candidate: move twisting, scaling, reduction, and narrowing steps across stage boundaries when this reduces passes over memory, but only with a range proof.
- Candidate: split base-case weighted convolution strategy by algebraic property of the weight; use 2-NTT when a square root exists and Karatsuba/TMVP otherwise.
- Candidate: use crude approximations for Barrett reduction only when multiplier pressure is the bottleneck and the wider output range is acceptable.
- Candidate: for heavily optimized SIMD code, pair test vectors with formal range/overflow verification or an equivalent exhaustive/model-based argument.
- Candidate: if direct verification of fully optimized assembly is impractical, verify a lower-optimization model and then use logical equivalence checking against the optimized binary.

## Case-study-only observations

- The specific target modulus `x^761 - x - 1`, modulus `q = 4591`, and parameter sets `sntrup761`/`ntrulpr761` are NTRU Prime case-study material.
- The exact values `nmain = 1440`, `nlow = 81`, transform shape `90 = 10 x 9`, and block size `16` are tuned to this parameter set and Neon implementation.
- The output scale factor `170` and the final multiply by `1/170` are artifacts of this transform schedule.
- The comparison against Hwang 2024 is specific to NTRU Prime polynomial multiplication on ARM cores.
- The crude Barrett trick with division by `4096` is tailored to `q = 4591` or moduli close to `2^12`; it is not a general Barrett replacement.

## Do-not-generalize warnings

- Do not infer that a monomial factor `x^m` is always better than cyclotomic, Schoenhage/Nussbaumer, or coefficient-switching approaches.
- Do not reuse `nmain = 1440` or `nlow = 81` for another ring without redoing the product-degree, root-availability, and reconstruction analysis.
- Do not assume zero-skipping pays off unless the zero positions can be regularized without excessive code size or twisting cost.
- Do not assume a raw shift can replace multiplication by a small constant; overflow may invalidate the transformation.
- Do not delay reductions unless the later stage can safely absorb the wider range.
- Do not rely on test vectors alone for aggressive lazy reduction or packed SIMD code.
- Do not assume compiler intrinsics preserve the intended instruction schedule under `-O3`; inspect or verify generated assembly.
- Do not treat this NTRU Prime case study as the main scope of the final skill library.

## Missing details / papers or repos to inspect

- Locate the implementation artifact or repository for this paper if available outside the PDF; no repository URL was found in the extracted PDF text.
- Inspect CryptoLine models/scripts for the `-O1` correctness proofs and `-O3` equivalence checks.
- Inspect [BBCT22] for truncated Schoenhage/Nussbaumer comparison.
- Inspect [HLY24] and [Hwa24] for prior NTRU Prime vectorized FFT designs.
- Inspect [CCHY23] for TMVP methods used in size-8 base cases.
- Inspect [BHK+22] and [HKS23] for Barrett multiplication and generalized integer-approximation bounds.
- Inspect [HLS+22] and [LLS+24] for CryptoLine proof hints and equivalence-checking workflow.
- Inspect ARM Neon documentation for exact semantics of `sqrdmulh`, `mls`, `uzp1`, `sshr`, and lane narrowing behavior.

## Candidate target skill references

- `core-references/auxiliary-crt-modulus-selection.md`
- `core-references/monomial-factor-crt.md`
- `core-references/weighted-convolution-basecases.md`
- `core-references/time-shift-zero-skipping.md`
- `core-references/barrett-variant-selection.md`
- `core-references/range-verification.md`
- `core-references/formal-verification-workflow.md`
- `platform-references/aarch64-neon.md`
- `platform-references/neon-narrowing-arithmetic.md`
- `platform-references/cryptoline.md`
- `validation-tasks/new-ring-crt-design-record.md`
- `validation-tasks/lazy-reduction-range-proof.md`
- `validation-tasks/optimized-assembly-equivalence.md`
