# Paper Note: Jumping for Bernstein-Yang Inversion

Source id: `jumping-by-inverse-2024`

Source file: `../sources/JumpingBYInverse-2024-644.pdf`

Authors: Li-Jie Jian, Ting-Yuan Wang, Bo-Yin Yang, Ming-Shing Chen

Year: 2024

## Role

Primary source for applying jumpdivstep to constant-time polynomial inversion with optimized polynomial matrix multiplication on ARMv8 NEON. Use this as evidence for transform reuse across recursive matrix-vector and matrix-matrix products, length-specific multiplication selection, and benchmark behavior for NTRU Prime inversion. Treat NTRU Prime as a case study.

## What this source is good for

- Understanding when a lower-asymptotic recursive algorithm needs careful multiplication-library design to beat a simpler iterative baseline.
- Studying polynomial matrix-vector and matrix-matrix multiplication where transform cost dominates pointwise multiplication cost.
- Extracting engineering patterns for recursive jumpdivstep structures over many polynomial lengths.
- Comparing schoolbook, Karatsuba, Toom-Cook, Rader, Bruun, Schoenhage, and Good-Thomas choices at concrete lengths.
- Seeing how storage representation of transition-matrix rows affects vectorized polynomial multiplication.
- Capturing ARMv8 NEON implementation tactics for small polynomial products and finite-field inversion workloads.

## Rings / operations covered

- Case-study rings for Streamlined NTRU Prime: `F_q[x]/<x^p - x - 1>` and `F_3[x]/<x^p - x - 1>`.
- Case-study parameter sets include `sntrup653`, `sntrup761`, and related `sntrup` sizes.
- Main operation: polynomial inversion via Bernstein-Yang constant-time GCD.
- `divstepx`: iterative division-step batches with transition matrix tracking.
- `jumpdivstep`: recursive divide-and-conquer division steps using polynomial matrix-vector and matrix-matrix multiplication.
- Polynomial matrix operations include `2 x 2` matrix-vector updates and `2 x 2` transition-matrix products.
- Polynomial multiplication over `F_q[x]` for prime `q`, mostly `q < 2^16`; NTT-based implementations in the paper are tailored to `q = 4591`.
- Separate bit-sliced treatment for `F_3` coefficients in `inv3ntrup761`.

## Transform or decomposition techniques

- Schoolbook multiplication for very small base cases.
- Karatsuba for short lengths where transform overhead is too large.
- Toom-Cook for medium lengths and for moduli where roots of unity are unavailable or inconvenient.
- Cooley-Tukey NTT when `q - 1` contains enough power-of-two factors.
- Bruun FFT for cases where `q - 1` has few powers of two but `q + 1` supports the needed structure.
- Good-Thomas FFT for coprime-factor decompositions and as an initial decomposition layer.
- Rader and truncated Rader for prime-size or cyclotomic components with larger odd roots of unity.
- Schoenhage when no suitable roots of unity are available, at the cost of lifting to larger polynomial rings.
- Radix-2 and radix-3 jumpdivstep structures; radix-3 can save more transforms when total step counts allow it.
- Transform reuse across the two matrix-vector products and the matrix-matrix product inside jumpdivstep.

## Modular arithmetic techniques

- Barrett reduction for direct modular reduction and known-factor modular multiplication.
- Barrett multiplication uses NEON-style `qrdmulh`/rounded high multiply and `mls`/multiply-subtract patterns.
- Montgomery multiplication is used for many consecutive multiplications, especially in `divstepx`.
- Known-factor Montgomery can precompute `bR mod q` and related constants to save instructions and avoid separate inverse mapping.
- The paper follows prior Neon NTT arithmetic for Barrett and Montgomery reductions.
- For `F_3`, arithmetic is represented bit-sliced across registers and converted to wider lane arithmetic for polynomial products.

## Platform-specific implementation details

- Target platform family: ARMv8 with NEON SIMD.
- NEON has 32 128-bit SIMD registers and supports two 64-bit, four 32-bit, eight 16-bit, or sixteen 8-bit integer lanes per register.
- Small `8 x 8` polynomial multiplication uses an Extend method with `SMULL` to multiply 16-bit lanes into 32-bit products, accumulating before Barrett reduction back to 16-bit.
- Batched `8 x 8` multiplication improves throughput for eight parallel products by organizing same-degree coefficients in registers, replacing some `EXT` data movement with register access and using `TRN` transposes around the batch.
- Storage representations for transition matrices are designed around vector-register utilization and coefficient alignment.
- Saturated, sheared, and unsaturated `divstepx` representations trade off storage utilization, degree alignment, masks, `EXT`, and output transforms.
- Unsaturated `divstepx` is the preferred representation when possible; sheared `divstepx` is used to fill missing steps.

## Data layout / vectorization details

- `divstepx` raises the degree of `(u, v)` on each iteration, creating degree/alignment differences between `(u, v)` and `(q, r)`.
- Saturated representation rotates storage to keep a possible degree-`n` term, then uses masks and conditional additions for the overflow case.
- Sheared representation skips the last degree raising and uses `EXT` instructions to adjust degree alignment, but creates less friendly matrix-matrix products.
- Unsaturated representation performs fewer divsteps than the storage size, avoiding saturated/sheared overhead and allowing clean NTT-representation operations.
- Matrix-vector multiplication in NTT representation requires input transforms for matrix/vector operands, pointwise products, and output transforms.
- Matrix-matrix multiplication can reuse NTT representations of transition matrices from prior matrix-vector operations.
- Consecutive matrix-matrix products can keep intermediate transition matrices in NTT representation, reducing output/input transform churn.
- For reciprocal computation, only the final `v` polynomial is needed, allowing reduced matrix products in upper recursion layers.

## Coefficient range assumptions

- Most finite-field polynomial multiplication implementations in the paper target `q < 2^16`.
- NTT-based multiplication tables are specifically for `q = 4591`.
- Barrett reduction outputs are intended to produce centered representatives with bounded magnitude, such as `|x| <= (q - 1)/2` in the paper's algorithms.
- Montgomery arithmetic keeps values in Montgomery space for chains of multiplications and maps back when needed.
- `F_3` implementation uses two-bit bit-sliced coefficients and processes 128 coefficients per register grouping.
- For future use, each new ring must reestablish coefficient bounds for vector-lane width, transform depth, matrix accumulation, and final reduction.

## Benchmark methodology

- Benchmarks are reported in cycle counts.
- Platforms reported: Cortex-A53, Cortex-A72, Cortex-A76, and Apple M1.
- Length-specific multiplication comparisons are shown primarily on Cortex-A72.
- Table 3 reports operation costs for polynomial multiplication, matrix-vector multiplication, matrix-matrix multiplication, and jump operation costs across lengths and algorithms.
- Table 4 extrapolates `jumpdivstep` cost by recursion-layer depth for `invsntrup761`.
- Final inversion benchmarks compare `divstepx` and `jumpdivstep` for `invsntrup761`, `inv3ntrup761`, and `invsntrup653`.
- Key-generation benchmarks compare reference SUPERCOP, prior `divstepx`, and this `jumpdivstep` implementation for `sntrup761`.
- Source code is reported at `https://github.com/Jumpdivstepsx/Jumping4Bernstein-YangInversion.git`.

## Generalizable rule candidates

- Candidate: for recursive polynomial-matrix algorithms, choose multiplication routines by total transform reuse across the whole recursion node, not by standalone polynomial multiplication speed.
- Candidate: keep transition matrices in transform representation when a following matrix-matrix product can consume them directly.
- Candidate: consider radix-3 recursive decomposition when step counts allow consecutive matrix-matrix products with fewer transforms.
- Candidate: design the base multiplication library across all lengths required by the recursion tree, not just the top-level ring dimension.
- Candidate: use unsaturated storage when vector-register storage has spare capacity and it avoids masks, rotations, and overflow fixups.
- Candidate: supplement unsaturated leaves with evenly placed sheared leaves when exact step counts require more divsteps.
- Candidate: for inversion-like tasks where only one transition-matrix entry is needed, reduce upper-layer matrix products instead of computing the full matrix.
- Candidate: evaluate NTT-based multiplication inside its caller's transform pipeline; it may win even when Karatsuba or Toom-Cook is faster as a standalone multiply.
- Candidate: for small polynomial products on NEON, compare scalar schoolbook, Karatsuba, and batched extended-lane schoolbook before using heavier transforms.

## Case-study-only observations

- `sntrup761`, `sntrup653`, `invsntrup761`, `inv3ntrup761`, and NTRU Prime key generation are case studies.
- The exact recursion tree for `invsntrup761` and `invsntrup653` is specific to those parameter sets and vector storage choices.
- The use of `q = 4591` roots for Rader/truncated Rader is specific to that modulus.
- The reported layer-depth optimum and cycle counts are tied to the chosen ARMv8 NEON implementation and platforms.
- The `F_3` bit-slice strategy is relevant as an example of coefficient-domain specialization, not a general rule for arbitrary small fields.

## Do-not-generalize warnings

- Do not assume jumpdivstep beats divstepx for all polynomial sizes; the paper shows it needs enough length and careful overhead reduction.
- Do not choose NTT, Karatsuba, or Toom-Cook from standalone multiplication benchmarks only; caller-level transform reuse can change the result.
- Do not reuse the exact NTRU Prime recursion structure for a new ring without recomputing degree bounds, step counts, and storage alignment.
- Do not assume Rader/truncated Rader applies unless the coefficient field has the required roots of unity.
- Do not assume Schoenhage is preferable merely because it is general; lifting doubles polynomial length in this treatment.
- Do not assume saturated storage is best because it fills registers; masks and overflow handling can dominate.
- Do not treat NTRU Prime inversion as the final skill scope; it is evidence for broader polynomial-matrix and transform-reuse design.

## Missing details / papers or repos to inspect

- Implementation repository: `https://github.com/Jumpdivstepsx/Jumping4Bernstein-YangInversion.git`.
- Bernstein-Yang 2019 for the formal constant-time GCD and jumpdivstep definitions.
- Neon NTT 2021 for Barrett/Montgomery sequences used as arithmetic building blocks.
- Hwang 2024 / HLY24 for truncated Rader and vectorized NTRU Prime multiplication details.
- ACC+21, BBCT22, and related NTRU Prime polynomial multiplication papers for prior top-level multiplication strategies.
- ARMv8-A architecture reference for exact NEON instruction semantics.
- Source code should be inspected to recover exact benchmark harness, compiler flags, and platform setup not fully detailed in the extracted text.

## Candidate target skill references

- `core-references/polynomial-matrix-multiplication.md`
- `core-references/jumpdivstep-transform-reuse.md`
- `core-references/recursive-inversion-cost-model.md`
- `core-references/length-specific-multiplication-library.md`
- `core-references/divstep-storage-representations.md`
- `core-references/reduced-transition-matrix-products.md`
- `platform-references/aarch64-neon.md`
- `platform-references/neon-small-polymul.md`
- `platform-references/neon-barrett-montgomery.md`
- `validation-tasks/recursive-cost-model-check.md`
- `validation-tasks/transform-reuse-accounting.md`
- `validation-tasks/new-parameter-recursion-tree.md`
