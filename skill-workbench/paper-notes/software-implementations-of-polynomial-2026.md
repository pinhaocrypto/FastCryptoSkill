# Paper Note: Software Implementations of Polynomial Multiplications for Lattice-Based Cryptosystems

Source id: `software-implementations-of-polynomial-2026`

Source file: `../sources/software-implementations-of-polynomial.pdf`

Author: Vincent Bert Hwang

Year: 2026

## Role

Router and engineering index for future skill construction. Use this source to locate techniques, platform constraints, benchmarking conventions, and primary papers. Do not use it alone as final authority for algorithm details when a cited primary paper or artifact exists.

## What this source is good for

- Mapping the engineering design space for polynomial multiplication over rings used in lattice cryptography.
- Identifying which chapters to inspect for modular arithmetic, homomorphisms, coefficient-ring changes, polynomial-modulus choices, vectorization, platform details, and benchmark methodology.
- Finding primary-source papers and repositories for implementation details.
- Comparing platform-dependent choices across Armv7-M, Armv7E-M, Armv8-A Neon, AVX2, Cortex-M3, Cortex-M4, Cortex-A72, Apple M1/Firestorm, and Haswell.
- Producing candidate checklists for new polynomial rings and parameter sets.

## Rings / operations covered

- Generic polynomial rings and quotient rings, including `R[x]/<g>` and `Z_q[x]/<g>`.
- Polynomial products embedded into larger quotient rings such as `R[x]/<g'>` with `deg(g') >= 2 deg(g) - 1`.
- Rings where `g` divides `x^n - 1`, enabling truncated fast homomorphisms.
- Coefficient-ring replacement from `Z_q` to `Z_q'`, including products of coprime moduli.
- Module operations over polynomial rings, especially matrix-vector products and inner products.
- Quotient/compression computations derived from modular multiplication machinery.
- Case-study rings include `Z_q[x]/<x^256 + 1>`, cyclotomic rings for NTRU, and `Z_q[x]/<x^p - x - 1>` for NTRU Prime. These are examples only for the final skill library.

## Transform or decomposition techniques

- Karatsuba and Toom-Cook, including evaluation at finite points and infinity.
- Discrete Fourier Transform and Cooley-Tukey FFT/NTT.
- Good-Thomas FFT.
- Bruun FFT.
- Vector-radix FFT.
- Rader FFT.
- Localization and dyadic-rational style coefficient-ring embedding.
- Schoenhage and Nussbaumer FFTs.
- Coefficient ring switching.
- Polynomial-modulus embedding, evaluation at infinity, twisting, composed multiplication, truncation, incomplete transformation, striding, Toeplitz matrix-vector product, and padding.
- Optimization patterns include layer merging, instruction scheduling, interpolation memory reduction, and choosing between isomorphisms and monomorphisms.

## Modular arithmetic techniques

- Integer-approximation view of modular reduction.
- Montgomery multiplication, including scaling mitigation through precomputed constants.
- Barrett multiplication and the Barrett-Montgomery correspondence.
- Plantard multiplication, especially signed variants and range-quality analysis.
- Floor and round of fractions via modular multiplication.
- Platform implementations of modular multiplication and quotient/compression routines for Armv7-M, Armv7E-M, Armv8-A Neon, and AVX2.
- Armv8-A Neon modular arithmetic is strongly shaped by high-multiply instructions, especially `sqdmulh` and halving/subtractive constructions.
- Cortex-M3 constant-time constraints can make 32-bit modular multiplication substantially more expensive than variable-time alternatives.

## Platform-specific implementation details

- Armv7-M / Cortex-M3: 32-bit ISA, no mandatory DSP extension, long multiplication can be variable-time, constant-time 32-bit modular multiplication may require software emulation.
- Armv7E-M / Cortex-M4: DSP extension enables efficient 16-bit dual or packed arithmetic; some Plantard and Montgomery paths are especially relevant.
- Armv8-A Neon / Cortex-A72 and Firestorm: vector loads/stores, vector-by-vector multiplication, vector-by-scalar multiplication, high multiplication, and explicit scheduling matter.
- AVX2 / Haswell: vectorized modular multiplication, compression, and NTT paths are compared against scheme implementations.
- Instruction selection through intrinsics is not always one-to-one with assembly. The dissertation gives a matrix-multiplication example where loop order changes whether the compiler emits vector-by-vector style behavior or desired vector-by-scalar behavior.
- Assembly or carefully inspected compiler output is needed when exact instruction selection is material to performance or constant-time behavior.

## Data layout / vectorization details

- Vectorization-friendliness asks whether a homomorphism maps to vector-by-vector operations plus cyclic or negacyclic shifts.
- Permutation-friendliness adds the cost and shape of interleaving/transposition operations.
- Cyclic and negacyclic shifts can be implemented through extract operations or memory operations, depending on ISA and layout.
- Toeplitz matrix-vector products can exploit vector-by-scalar multiplication by arranging columns as vectors and reusing scalar operands.
- For matrix-vector products over polynomial rings, transformed operands can sometimes be reused across several products, amortizing transform and inverse-transform costs.
- Layer merging reduces memory traffic by composing adjacent homomorphism layers and keeping intermediate values in registers, but the useful merge depth is bounded by register pressure and coefficient range.
- Data layout decisions must be tied to the target platform's vector width, available permutation operations, register count, and scalar-lane multiply support.

## Coefficient range assumptions

- Modular multiplication results are tracked by bounds relative to `q`, machine word precision `R`, and the quality of the reduction method.
- For radix-2 Cooley-Tukey layer merging, the thesis records a traditional range argument: if modular multiplication output is bounded by `theta q` and inputs are bounded by `a`, then after `l` butterfly layers coefficients are bounded by `l theta q + a`; overflow is avoided when this is below `R/2`.
- Plantard analysis depends on signed ranges, odd `q`, input bounds, and whether the approximations keep outputs in intervals such as `[-q/2, q/2)`.
- Any final skill for new rings must require explicit range proofs or checked inequalities before recommending lazy reductions, layer merging, or reduced-width coefficient storage.

## Benchmark methodology

- Cortex-M3 benchmarks use `nucleo-f207zg` with `stm32f207zg`, 30 MHz for literature consistency, cross-compiled with `arm-none-eabi-gcc`.
- Cortex-M4 benchmarks use `stm32f4discovery` with `stm32f407vg`, FPU, flash/CCM memory, 24 MHz for literature consistency.
- Cortex-A72 benchmarks use Raspberry Pi 4 at 1.5 GHz and cycle counter access via `mrs`.
- Firestorm benchmarks use Apple M1 Pro at 3.23 GHz with macOS private API access to cycle counters.
- Haswell benchmarks use Intel Core i7-4770K at nominal 3.5 GHz, `rdtsc`, Turbo Boost off, and hyperthreading off.
- Common functions include ChaCha20 PRNG, Keccak/SHA3, sorting networks, and SHA2 implementations from cited packages.
- The dissertation reports platform-dependent statistics: median cycles for Cortex-A72 and average cycles for Firestorm; scheme chapters also include polynomial arithmetic, inner product, matrix-vector, and full cryptographic operation timings.
- Correctness and compatibility against test vectors are part of the benchmark flow.
- Cycle count is the primary optimization metric; memory consumption and code size are acknowledged but not the central objective except when binaries must fit target boards.

## Generalizable rule candidates

- Candidate: first characterize the target ring `Z_q[x]/<g>` by factorization properties of `g`, especially whether `g` divides `x^n - 1` for smooth `n`.
- Candidate: if a native fast isomorphism exists for the target ring, optimize low-level arithmetic before introducing larger monomorphic embeddings.
- Candidate: if no native fast isomorphism exists, compare coefficient-ring replacement `Z_q -> Z_q'`, polynomial-modulus replacement `g -> g'`, and replacing both.
- Candidate: choose `g'` and `q'` jointly with the platform, not purely from asymptotic complexity.
- Candidate: when switching to `Z_q'`, consider CRT products of coprime moduli only after checking platform-specific modular multiplication throughput and reconstruction/range cost.
- Candidate: for vector targets, include vectorization-friendliness, permutation-friendliness, vector-by-scalar support, register pressure, and load/store traffic in the transform choice.
- Candidate: for matrix-vector workloads, prefer transform-focused homomorphisms when transform reuse dominates, but verify against base-multiplication cost on the target platform.
- Candidate: derive a coefficient range budget before deciding butterfly merge depth, lazy reductions, or signed centered representatives.
- Candidate: validate benchmark comparisons with the same PRNG/hash/common routines where full-scheme numbers are involved.

## Case-study-only observations

- Dilithium, Kyber, NTRU, NTRU Prime, and Saber chapters provide worked examples of applying the design space to known schemes.
- NTRU Prime examples illustrate unusual polynomial moduli and transformations for `x^p - x - 1`.
- Saber examples illustrate matrix-vector/product reuse and when transformation-focused choices matter.
- Kyber and Dilithium examples illustrate NTT-heavy rings where parts of the transform structure are scheme-defined.
- NTRU examples illustrate non-NTT-friendly rings and cases where NTT approaches may beat Toom-Cook for larger dimensions.
- These observations should seed examples and validation tasks, not define the main scope of future skills.

## Do-not-generalize warnings

- Do not assume Kyber, Dilithium, NTRU, NTRU Prime, or Saber parameter choices are representative of new rings.
- Do not use cycle-count rankings from one platform as rules for another platform.
- Do not infer that the fastest asymptotic transform is the fastest implementation.
- Do not assume compiler intrinsics produce the desired assembly instruction sequence.
- Do not recommend lazy reduction without explicit coefficient-range analysis.
- Do not treat a monomorphism that works for one modulus shape as generally appropriate for another modulus shape.
- Do not generalize benchmark numbers unless common functions, compiler flags, clock settings, and measurement statistics match.
- Do not use the dissertation as the sole source for low-level algorithm details when it cites a primary implementation paper or artifact.

## Missing details / papers or repos to inspect

- `https://github.com/vincentvbh/PhD_thesis_MPI-SP` and Zenodo archive `10.5281/zenodo.15847923` for code, benchmark scripts, common functions, instruction benchmarks, macros, and modular arithmetic implementations.
- ACC+20: Polynomial multiplication in NTRU Prime on Cortex-M4.
- CHK+21: NTT multiplication for NTT-unfriendly rings, including Saber and NTRU.
- AHKS22: Faster Kyber and Dilithium on Cortex-M4.
- BHK+21: Neon NTT for Dilithium, Kyber, and Saber on Cortex-A72 and Apple M1.
- CCHY24: Algorithmic views of vectorized polynomial multipliers for NTRU.
- HLY24 and Hwa24c: Armv8-A Neon and AVX2 work for NTRU Prime polynomial multiplication.
- HLS+22: Verified NTT multiplications with CryptoLine.
- ABKK23: Auditable high-performance assembly via constraint solving.
- Primary scheme specifications only as examples and test fixtures, not as scope drivers.

## Candidate target skill references

- `core-references/modular-arithmetic.md`
- `core-references/transform-selection.md`
- `core-references/ring-and-modulus-analysis.md`
- `core-references/range-analysis.md`
- `core-references/benchmark-methodology.md`
- `platform-references/armv7-m.md`
- `platform-references/armv7e-m.md`
- `platform-references/aarch64-neon.md`
- `platform-references/avx2.md`
- `platform-references/vectorization-layout.md`
- `validation-tasks/range-proof-checklist.md`
- `validation-tasks/benchmark-comparability-checklist.md`
- `validation-tasks/new-ring-transform-decision-record.md`
