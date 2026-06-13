# Paper Note: A Survey of Polynomial Multiplications for Lattice-Based Cryptosystems

Source id: `survey-polymul-lattice-2024`

Source file: `../sources/SurveyofPolyMulforLattice-2023-1962.pdf`

Author: Vincent Hwang

Year: 2024

## Role

Survey, taxonomy, and cross-platform comparison source. Use it to organize engineering concepts and route future work to primary papers, artifacts, and implementation repositories. Do not treat it as primary evidence for low-level algorithm details when an original implementation paper exists.

## What this source is good for

- Building a taxonomy of polynomial multiplication techniques for rings of the form `Z_q[x]/<x^n - alpha x - beta>`.
- Separating three engineering axes: modular arithmetic, algebra homomorphisms/decompositions, and vectorization.
- Comparing how the same algebraic idea changes under Armv7-M, Armv7E-M, Armv8-A, AVX2, and related vector extensions.
- Identifying which implementation papers introduced or refined specific modular arithmetic and transform choices.
- Collecting candidate prompts/checklists for new polynomial rings and parameter sets.
- Locating platform-independent C reference implementations from the survey artifact repository.

## Rings / operations covered

- Main structural family: `Z_q[x]/<x^n - alpha x - beta>`.
- Multiplication in quotient rings `R[x]/<g>`, including direct product decompositions through homomorphisms.
- Polynomial multiplication in `R[x]` followed by reduction modulo a target polynomial.
- Embedding products into a larger modulus `h` when the target modulus is not immediately transform-friendly.
- Coefficient-ring injection `R -> R'`, including localization, symbolic root adjunction, and coefficient-ring switching.
- Matrix-vector and inner-product workloads over polynomial rings.
- Toeplitz matrix-vector products derived from multiplication modulo `x^n - alpha x - beta`.
- Case-study rings include Kyber/Dilithium negacyclic rings, Saber power-of-two modulus rings, NTRU cyclotomic/cyclic variants, and NTRU Prime trinomials. These are examples only for the final skill scope.

## Transform or decomposition techniques

- Cooley-Tukey FFT/NTT for factorizable dimensions and suitable roots of unity.
- Good-Thomas FFT for coprime factorizations, often saving multiplications when definable.
- Bruun-like FFTs for trinomial factors when binomial roots are unavailable or less convenient.
- Rader FFT for odd-prime dimensions by converting cyclic transforms into size-`n-1` cyclic convolution.
- Karatsuba and Toom-Cook as flexible monomorphic decompositions requiring inverses of certain integers.
- Localization to adjoin missing integer inverses, especially powers of two used by interpolation.
- Schoenhage and Nussbaumer FFTs to adjoin symbolic principal roots of unity by changing the polynomial modulus.
- Coefficient-ring switching to a larger modulus or CRT product where roots/inverses are available.
- Polynomial-modulus techniques: embedding, evaluation at infinity, twisting, composed multiplication, truncation, incomplete transformation, striding, and Toeplitz matrix-vector product.
- Dualization/transposition of bilinear systems to derive Toeplitz-style multiplication algorithms from ordinary polynomial multiplication algorithms.

## Modular arithmetic techniques

- Integer approximations unify modular reduction views used by Montgomery, Barrett, and Plantard multiplication.
- Montgomery arithmetic is framed around exact low/long/high multiplication variants and possible scaling.
- Barrett multiplication is treated as a multiplicative form of Barrett reduction and related to Montgomery through integer approximations.
- Plantard arithmetic is treated as a higher-precision/middle-product style method with strong relevance to microcontroller instruction sets.
- Multiplication instructions are categorized as low, high, and long multiplications, with accumulative/subtractive variants.
- Power-of-two coefficient moduli can use bit masking/logical reduction, but the survey leaves even moduli with odd factors mostly outside its detailed treatment.
- Constant-time status depends not only on formulas but also on instruction timing and microarchitecture.

## Platform-specific implementation details

- Armv7-M: limited multiplication support makes some long/high products slow, unusable, unavailable, or variable-time; Barrett-style approaches may be attractive when long/high multiplication is weak.
- Armv7E-M: DSP instructions enable packed 16-bit arithmetic and are important for Montgomery, Barrett, and Plantard variants.
- Armv8-A Neon: supports vector-by-vector and vector-by-scalar operations; transform and data layout choices must account for 128-bit registers and permutation costs.
- AVX2: supports 16-bit and 32-bit vector operations but lacks some native 32-bit multiplication patterns that make Armv8-A conclusions non-portable.
- Vector extensions differ in available low/high/long multiplication forms; the survey's instruction tables are useful as a first routing aid.
- Implementation claims about a technique should be checked against the primary architecture-specific paper because the survey is comparative, not exhaustive.

## Data layout / vectorization details

- Vectorization-friendliness means a homomorphism can be mapped to vector-by-vector arithmetic plus cyclic or negacyclic shifts.
- Cyclic/negacyclic shifts can be implemented through vector extract operations or memory operations.
- Permutation-friendliness expands vectorization-friendliness by allowing interleaving/transposition-style permutations.
- A transform's domain dimension must be compatible with the vector length for straightforward vectorization-friendly mappings.
- For vector-by-vector targets, the survey recommends composing a vectorization-friendly homomorphism with a permutation-friendly one.
- For vector-by-scalar targets, polynomial multiplication modulo `x^n - alpha x - beta` can be reframed as Toeplitz matrix-vector products.
- Small-dimensional Toeplitz matrix-vector products are especially relevant when vector-by-scalar multiplication is efficient and can reduce permutation pressure.
- Homomorphism caching and module-homomorphism caching are important for matrix-vector workloads where one transformed operand is reused.

## Coefficient range assumptions

- Modular arithmetic sections track representatives in bounded sets such as `Z_R`, with `R = 2^16` or `2^32` in the surveyed implementations.
- For coefficient-ring switching, signed products can require a replacement modulus `q'` large enough for integer products before reduction back to `q`.
- If one operand is small, as in several case studies, the required `q'` can be much smaller than the generic big-by-big bound.
- Localization often means carrying one or more extra bits so a later shift/extraction recovers the intended value.
- Plantard and Barrett/Montgomery choices depend on input bounds, output representative bounds, and the approximation used.
- Future skills for new rings must require explicit coefficient growth accounting before selecting modulus switching, localization depth, lazy reduction, or packed-width storage.

## Benchmark methodology

- This survey does not define one unified benchmark harness.
- It synthesizes numerical evidence from implementation papers and organizes advances by architecture/extension and scheme.
- Benchmark claims should be traced to the cited primary papers, because platform settings, compiler/toolchain versions, common routines, and reported statistics differ.
- Useful comparative dimensions in this source are architecture/extension coverage, arithmetic primitive choice, transform family, vectorization strategy, and whether the implementation targets big-by-small, big-by-big, inner-product, or matrix-vector workloads.
- The survey artifact repository provides platform-independent C implementations intended to ease later platform-specific optimization work.

## Generalizable rule candidates

- Candidate: classify a new target ring first by modulus shape `x^n - alpha x - beta`, coefficient modulus `q`, available roots/inverses, and operand-size profile.
- Candidate: separate the choice of modular arithmetic from the choice of transform; both must be matched to the target platform.
- Candidate: when an FFT is not directly definable, compare localization, Schoenhage/Nussbaumer-style polynomial-modulus extension, and coefficient-ring switching.
- Candidate: prefer Good-Thomas over Cooley-Tukey only when its defining conditions hold and its saved multiplications outweigh data-layout/permutation costs.
- Candidate: consider Bruun-like decompositions when trinomial factors exist but binomial factors/roots are unavailable.
- Candidate: consider Rader for prime-size transform components, but include the cost of the resulting convolution and pre/post-processing.
- Candidate: consider Toom-Cook/Karatsuba when roots of unity are unavailable or coefficient-ring injection is cheaper than root-friendly transforms.
- Candidate: for vector-by-scalar platforms, test whether the target multiplication or transformed base multiplications can be expressed as small Toeplitz matrix-vector products.
- Candidate: for matrix-vector workloads, include homomorphism caching in the cost model before comparing transform families.
- Candidate: use survey tables as a routing map, then inspect the primary implementation before encoding a rule.

## Case-study-only observations

- Dilithium and Kyber examples mainly illustrate modular arithmetic tradeoffs in NTT-friendly negacyclic rings.
- Saber examples illustrate homomorphism caching in matrix-vector multiplication over a power-of-two coefficient modulus.
- NTRU examples illustrate Toeplitz matrix-vector product use and non-NTT-friendly ring engineering.
- NTRU Prime examples illustrate vectorized FFT design for unusual trinomials and how coefficient-field properties can make a prime FFT-, vectorization-, and permutation-friendly.
- FrodoKEM/Falcon discussion appears as future-work context, not core evidence for the current skill target.
- These examples should feed validation scenarios and paper-note cross-references only; they should not become the main scope of the skill library.

## Do-not-generalize warnings

- Do not generalize from a scheme-specific operand distribution to arbitrary new rings.
- Do not assume an algebraic transform is fast just because it has better asymptotic complexity.
- Do not transfer Armv8-A vector-by-scalar conclusions to AVX2 without checking instruction support and permutation cost.
- Do not treat a root-friendly coefficient modulus in one case study as representative of a new modulus.
- Do not assume localization is free; it may be cheap only when the wider representation stays within the same machine precision.
- Do not assume coefficient-ring switching is cheap; the replacement modulus may double bit-size or require CRT machinery.
- Do not treat this survey as primary evidence for cycle counts or exact assembly behavior.
- Do not infer final skill rules yet; keep these as candidates until primary papers, code, and validation tasks support them.

## Missing details / papers or repos to inspect

- Survey artifact repository: `https://github.com/Polynomial-Multiplications-for-Lattices/Polynomial-Multiplications-for-Lattices`.
- BHK+22b for Barrett multiplication, Montgomery/Barrett correspondence, and Armv8-A Neon implementation details.
- HKS23 for generalized integer approximations and Barrett multiplication on constrained microcontrollers.
- HZZ+22 and AMOT22 for signed Plantard arithmetic.
- CCHY24 for Toeplitz matrix-vector product and vector-by-scalar implementation details on Armv8-A.
- HLY24 and Hwa24 for NTRU Prime vectorized FFT design choices.
- BBCT22 for truncated Schoenhage/Nussbaumer FFTs for NTRU Prime.
- CHK+21 and ACC+21 for NTT-unfriendly rings, coefficient-ring switching, and multi-moduli implementations.
- IKPC20/IKPC22 for Toeplitz matrix-vector products in microcontroller settings.
- Primary scheme specs only for examples and tests, not scope definition.

## Candidate target skill references

- `core-references/polynomial-ring-classification.md`
- `core-references/modular-arithmetic-taxonomy.md`
- `core-references/transform-taxonomy.md`
- `core-references/coefficient-ring-injection.md`
- `core-references/polynomial-modulus-techniques.md`
- `core-references/toeplitz-vectorization.md`
- `core-references/homomorphism-caching.md`
- `platform-references/armv7-m.md`
- `platform-references/armv7e-m.md`
- `platform-references/aarch64-neon.md`
- `platform-references/avx2.md`
- `validation-tasks/new-ring-design-checklist.md`
- `validation-tasks/primary-source-routing-checklist.md`
- `validation-tasks/vectorization-cost-model.md`
