# Implementation Archetypes from Paper Notes

This file extracts implementation archetypes from the paper notes in this
directory. It is an intermediate workbench artifact, not a final skill and not a
set of final rules.

Scope constraint: Kyber, Dilithium, NTRU, NTRU Prime, Saber, and related named
systems are examples only. The intended downstream skills must support new
polynomial rings and new parameter sets.

## NTT-friendly power-of-two cyclic or negacyclic ring

### Typical examples

- Kyber-like negacyclic rings over an odd prime field with a power-of-two degree.
- Dilithium-like negacyclic rings with a larger odd prime field.
- Saber-like rings after switching from a power-of-two coefficient modulus to an
  NTT-friendly odd modulus.
- Generic targets of the form `F_q[x]/<x^n + 1>` or `F_q[x]/<x^n - 1>` where
  `n` is a power of two and suitable roots are available.

### General problem shape

The ring degree aligns with radix-2 transform structure and the coefficient
ring supplies the required roots of unity. Multiplication can often be reduced
to forward transform, pointwise multiplication, and inverse transform, with
complete or incomplete transforms depending on the target modulus and base-case
cost.

### Candidate transformations

- Cooley-Tukey forward NTT and Gentleman-Sande inverse NTT.
- Complete NTT when the target ring is fully diagonalized by available roots.
- Incomplete NTT when the remaining base rings are cheap and avoid expensive
  permutations or root requirements.
- Multi-layer butterflies, especially four-layer groups on Armv8-A NEON when
  register pressure permits.
- Good-Thomas decomposition when the transform length factors into coprime
  sublengths.
- Twisting or sign handling for negacyclic multiplication.
- 16-bit arithmetic, 32-bit arithmetic, or CRT/RNS variants depending on
  coefficient size and platform throughput.

### Platform-sensitive concerns

- SIMD lane width and vector register count determine how many butterfly layers
  can be fused before transposes or lane permutations dominate.
- Armv8-A NEON implementations must account for separate multiplier pipelines,
  rounding multiply instructions, and the cost of widening/narrowing.
- Apple M-series and Cortex-A cores may favor different instruction schedules
  even for the same algebraic transform.
- Cortex-M4 and other microcontrollers are more sensitive to code size, stack
  use, and load/store pressure than server or mobile cores.
- Transform caching can help module/matrix-vector products, but only if the same
  operand is reused enough times to amortize storage and precomputation.

### Modular arithmetic concerns

- Pick Barrett, Montgomery, Plantard, or integer-approximation formulas based on
  modulus size, known constants, lane width, and available multiply-high
  instructions.
- Distinguish one-known-factor multiplication, two-unknown multiplication, and
  accumulated pointwise products; each has different reduction opportunities.
- Lazy reduction is useful only with a documented coefficient range budget.
- Inverse NTT scaling must be compatible with the chosen modulus and root table.

### Validation checklist

- Prove the required root order exists in the selected coefficient ring.
- Verify the forward and inverse transform compose to the identity with the
  intended scaling.
- Check negacyclic or cyclic sign conventions against the target polynomial.
- Track coefficient ranges across every fused layer and lazy reduction window.
- Compare complete and incomplete NTTs in the full caller context, not just as
  isolated kernels.
- Confirm constant-time table access, reductions, and pointwise multiplication.

### Warnings against overfitting to the examples

- A power-of-two degree alone does not make a ring NTT-friendly; roots, scaling
  inverses, and reduction costs matter.
- Kyber and Dilithium parameter choices should not be treated as default design
  points for new rings.
- A fast standalone NTT kernel can be slower end-to-end if it increases
  permutations, cache traffic, or base-case multiplication cost.

## Incomplete-NTT ring with cached transformed operands

### Typical examples

- Kyber-like and Saber-like module multiplications where a public matrix or
  vector operand is reused in transformed form.
- Asymmetric multiplication patterns where one operand stores more NTT-derived
  information than a conventional transform output.
- Matrix-vector products using cached homomorphic images of one side.

### General problem shape

The transform does not fully reduce multiplication to scalar products. Instead,
the polynomial product is mapped into small residual rings. These residual
products are cheap enough that avoiding extra transform layers and permutations
is beneficial. Reused operands can carry expanded transformed state to reduce
later multiplication cost.

### Candidate transformations

- Incomplete radix-2 NTT with small base multiplication.
- Asymmetric transformed representations, such as storing additional
  root-multiplied values for one operand.
- Cached matrix or vector transforms for repeated module operations.
- Heavy/light transform variants where the precomputed side pays extra work.
- Residual base multiplication with specialized short kernels.

### Platform-sensitive concerns

- Extra cached values increase memory traffic and may change cache residency.
- Register pressure can dominate if the residual multiplication is fused with
  accumulation.
- SIMD-friendly residual layouts should be chosen together with the transform
  layer cutoff.
- On microcontrollers, precomputation storage may be more expensive than saved
  arithmetic.

### Modular arithmetic concerns

- Residual base multiplication may need wider accumulation than a single
  butterfly layer.
- Known-factor reductions can be used for root constants or cached multiples.
- Lazy reduction bounds must include both transform residues and residual
  multiplication outputs.

### Validation checklist

- Show that the incomplete transform plus residual multiplication is equivalent
  to the target ring product.
- Confirm the base ring constants and sign/wrap behavior.
- Count reuse sites before accepting cached transformed representations.
- Measure memory traffic and cache effects in the full matrix-vector workload.
- Verify that cached state does not create API ambiguity about representation.

### Warnings against overfitting to the examples

- Cached transforms help repeated operand workloads, not arbitrary one-shot
  polynomial multiplication.
- The best cutoff layer is platform- and parameter-specific.
- Scheme APIs may expose precomputed forms for protocol reasons; do not assume
  a new ring should expose the same representation.

## Prime-degree non-power-of-two target ring

### Typical examples

- Prime-degree trinomial rings such as `F_q[x]/<x^p - x - 1>`.
- NTRU Prime-like multiplication and inversion workloads.
- The `x^761 - x - 1` case study that embeds into an auxiliary CRT modulus.
- Generic prime-degree targets where direct radix-2 NTT structure is absent.

### General problem shape

The target modulus does not directly match a convenient transform length.
Implementation must choose between direct multiplication, recursive
decomposition, embedding into a larger transform-friendly ring, or CRT over an
auxiliary polynomial modulus. Reduction back to the target ring is a central
cost and correctness issue.

### Candidate transformations

- Auxiliary CRT modulus `g'` chosen so multiplication can happen in easier
  factors and then be reconstructed.
- Embedding into cyclic or quasi-cyclic transform lengths followed by target
  reduction.
- Rader or truncated Rader transforms for prime-length or small odd factors.
- Good-Thomas decomposition after padding or selecting a composite auxiliary
  length.
- Bruun, Schoenhage, or Nussbaumer transforms when they fit the coefficient ring
  and platform.
- Karatsuba or Toom-Cook for mid-size subproblems.
- Coefficient switching when the native coefficient ring lacks useful roots.

### Platform-sensitive concerns

- Auxiliary lengths should be chosen for root availability, product degree,
  vector layout, and memory movement together.
- Zero padding and time-shift tricks can save work only if the zero structure
  survives the chosen layout.
- Inverse CRT and final target reduction should be merged with stores when
  possible to avoid an extra pass.
- Parameter-specific kernels may become large and hard to maintain.

### Modular arithmetic concerns

- Modulus-specific Barrett variants can be effective, but each needs its own
  range proof.
- Lazy reductions must account for reconstruction from auxiliary factors.
- If coefficient switching is used, the temporary modulus must be large enough
  for exact reconstruction or controlled rounding.
- Roots, inverse lengths, and CRT constants must exist in the selected temporary
  coefficient ring.

### Validation checklist

- Prove the auxiliary representation is injective for all possible input
  products.
- Verify the reconstruction and reduction back to the target polynomial modulus.
- Track coefficient bounds before and after target reduction.
- Check that zero-skipping, shifted evaluation, or dropped terms are justified
  by algebra, not just by examples.
- Test equivalence against a straightforward reference implementation for the
  full parameter range.

### Warnings against overfitting to the examples

- The `761`, `1440`, and `81` choices from the case study are not generic
  constants.
- A prime degree does not imply Rader is best; Rader may increase constants,
  permutations, or modular reductions.
- A larger transform-friendly ring can lose to direct or recursive multiplication
  if data movement dominates.

## Cyclic or cyclotomic ring with mixed-radix factorization

### Typical examples

- Cyclic rings `F_q[x]/<x^n - 1>`.
- Cyclotomic rings used as intermediate or native multiplication domains.
- NTTRU/Falcon-like contexts where the modulus polynomial factors through
  roots of unity.
- Auxiliary cyclic factors used inside non-power-of-two embeddings.

### General problem shape

The modulus polynomial or an auxiliary modulus divides `x^m - 1`, but `m` may
not be a power of two. Efficient multiplication depends on factorization of the
transform length, root availability, and the cost of CRT permutations.

### Candidate transformations

- Mixed-radix Cooley-Tukey transforms.
- Good-Thomas decomposition for coprime factors.
- Rader for prime factors and truncated Rader when only part of the convolution
  is needed.
- Bruun, vector-radix, or split-radix variants when they reduce arithmetic or
  layout cost.
- Truncated transforms when operand degree or output range is smaller than the
  full cyclic product.
- Twisting when mapping between cyclic and negacyclic variants.

### Platform-sensitive concerns

- Coprime-factor CRT permutations can dominate arithmetic savings.
- Small odd radices may need custom butterflies that do not map cleanly to SIMD
  lanes.
- Root-table layout should match load patterns and avoid repeated scalar
  extraction.
- On vector machines, mixed-radix algorithms should be judged by shuffle count,
  not only multiplication count.

### Modular arithmetic concerns

- Each radix requires compatible roots and inverses in the coefficient ring.
- Mixed-radix scaling factors must be included in the inverse transform.
- Modular multiplication formulas may differ between power-of-two and odd-radix
  layers.
- Coefficient growth can vary by radix and by evaluation-point weights.

### Validation checklist

- Factor the transform length and document the exact root orders used.
- Verify CRT index mappings for Good-Thomas or related decompositions.
- Confirm inverse transform scaling and final coefficient order.
- Validate truncated outputs against full convolution for boundary degrees.
- Check whether the target ring is truly cyclic/cyclotomic or only embedded
  temporarily in one.

### Warnings against overfitting to the examples

- A cyclic auxiliary factor does not make the original target ring cyclic.
- Mixed-radix arithmetic counts are not sufficient predictors of speed.
- Factorizations that are good on NEON may be poor on AVX2 or Cortex-M4.

## Power-of-two coefficient modulus ring

### Typical examples

- Saber-like rings over `Z/(2^k)`.
- NTRU-like rings where native coefficient operations are reductions modulo a
  power of two.
- New rings with bitmask-friendly coefficient reduction but poor root
  structure.

### General problem shape

Native coefficient arithmetic is cheap because reduction is masking or
truncation, but the coefficient ring is not a field and may not supply suitable
roots of unity. Efficient multiplication may therefore use direct algorithms,
module-specific tricks, or coefficient switching to an auxiliary odd modulus.

### Candidate transformations

- Karatsuba, Toom-Cook, or schoolbook variants over the native coefficient ring.
- Toeplitz or transposed matrix-vector multiplication when one operand shape
  permits.
- Schoenhage or Nussbaumer-style methods over power-of-two structures.
- Coefficient switching to one or more NTT-friendly odd moduli.
- Incomplete NTT over an auxiliary modulus followed by reduction back to the
  native coefficient ring.

### Platform-sensitive concerns

- Native power-of-two arithmetic can be very fast on microcontrollers and may
  beat an auxiliary NTT despite worse asymptotics.
- Switching to 32-bit arithmetic can simplify transforms but increase memory
  bandwidth.
- SIMD implementations must balance masking, widening, and final narrowing
  costs.
- Secret or sparse operand distributions may change the best multiplication
  strategy, but relying on them narrows applicability.

### Modular arithmetic concerns

- Native reduction modulo `2^k` is simple, but intermediate products can exceed
  lane widths.
- Auxiliary odd moduli need exact reconstruction or bounded rounding back to
  `2^k`.
- RNS products must cover the full coefficient bound before reduction.
- Signed and unsigned interpretations must be fixed before range analysis.

### Validation checklist

- Establish the exact output convention modulo `2^k`.
- Prove auxiliary modulus or RNS capacity if coefficient switching is used.
- Track intermediate widths for native schoolbook, Karatsuba, or Toom variants.
- Validate reduction back from odd moduli against native multiplication.
- Test edge coefficients near wrap boundaries.

### Warnings against overfitting to the examples

- Saber-specific bounds and rounding behavior are not generic.
- Coefficient switching is not automatically faster than native arithmetic.
- A method optimized for small secrets may not apply when both operands are
  arbitrary dense polynomials.

## Coefficient-switching-based implementation

### Typical examples

- Saber-like multiplication implemented by switching to an NTT-friendly odd
  modulus.
- NTRU and NTRU Prime case studies that choose larger auxiliary moduli for
  transform availability.
- Generic rings where the native coefficient modulus does not support a desired
  transform.

### General problem shape

The implementation temporarily changes the coefficient ring to enable faster
polynomial multiplication, then maps the result back to the native coefficient
ring. Correctness depends on the switch preserving enough information about the
native product.

### Candidate transformations

- Single auxiliary prime modulus with required roots.
- CRT/RNS over several auxiliary primes.
- NTT, incomplete NTT, or mixed-radix NTT in the auxiliary coefficient ring.
- Embedding or padding in the polynomial dimension together with coefficient
  switching.
- Final rounding, modular reduction, or exact reconstruction back to the target
  ring.

### Platform-sensitive concerns

- Larger auxiliary moduli may force 32-bit or 64-bit arithmetic and increase
  bandwidth.
- Multiple RNS channels improve capacity but multiply memory movement and code
  size.
- Some platforms have efficient known-factor modular multiplication, making
  fixed root multiplications cheaper than generic products.
- The cost of conversion into and out of the auxiliary ring must be included in
  benchmarks.

### Modular arithmetic concerns

- The auxiliary modulus must support the required roots and inverse transform
  scaling.
- Reconstruction bounds must cover the largest possible product coefficient.
- Rounding-based switching requires explicit error bounds.
- Barrett, Montgomery, Plantard, or special reductions should be selected from
  the auxiliary modulus shape, not copied from a named scheme.

### Validation checklist

- State whether switching is exact reconstruction or approximate rounding.
- Prove product coefficient bounds before mapping back.
- Verify roots, inverse lengths, and CRT constants in every auxiliary modulus.
- Include conversion costs in performance measurements.
- Test against native reference multiplication over adversarial coefficient
  ranges, not just sampled protocol inputs.

### Warnings against overfitting to the examples

- A modulus chosen for one scheme's coefficient distribution may be too small
  for a new ring.
- The fastest auxiliary modulus on one microarchitecture may be poor on another.
- Coefficient switching can hide correctness assumptions about signed ranges and
  rounding.

## Toeplitz matrix-vector product implementation

### Typical examples

- NTRU-style multiplication written as Toeplitz matrix-vector products.
- Transposed or dualized Karatsuba and Toom-Cook variants.
- Weighted-convolution base cases in the new-trick case study.
- Module multiplication patterns where one operand can be treated as a fixed
  vector or matrix.

### General problem shape

Polynomial multiplication is recast as a structured matrix-vector product. This
can expose vector-by-scalar operations, improve reuse, or support transposed
algorithms that better match SIMD instructions.

### Candidate transformations

- Toeplitz matrix-vector product over the target or auxiliary ring.
- Dualization or transposition of Karatsuba, Toom-Cook, or transform leaf
  kernels.
- Weighted convolution converted to small Toeplitz products.
- Batched vector-by-scalar multiplication when the platform supports efficient
  scalar lane broadcast.
- Combination with coefficient switching or incomplete NTT at higher levels.

### Platform-sensitive concerns

- Armv8-A NEON has useful vector-by-scalar operations that can make TMVP
  attractive.
- AVX2 and other SIMD ISAs may not have the same scalar-lane economics.
- Matrix layout, column ordering, and broadcast patterns can dominate arithmetic
  count.
- TMVP leaf kernels should be benchmarked inside the caller transform or
  recursion tree.

### Modular arithmetic concerns

- One-known-factor reductions can be used when matrix entries or weights are
  fixed.
- Accumulation ranges may be larger than in butterfly layers.
- Lazy reduction must be proven across dot-product depth.
- Signed Toeplitz representations need consistent wrap and negation rules.

### Validation checklist

- Derive the Toeplitz matrix from the target polynomial modulus explicitly.
- Verify the transposed or dual algorithm against a direct product.
- Track dot-product accumulation bounds.
- Compare vector-by-scalar and vector-by-vector formulations on the target
  platform.
- Confirm constant-time memory access for matrix rows, columns, and weights.

### Warnings against overfitting to the examples

- TMVP is not a universal replacement for NTT; it is most compelling for certain
  short kernels, operand shapes, or SIMD ISAs.
- A dual algorithm with fewer multiplications may lose if it requires more
  shuffles or stores.
- Weighted-convolution tricks from one modulus may not transfer to another.

## Monomial-factor auxiliary CRT ring

### Typical examples

- The new-trick case study using an auxiliary modulus shaped like
  `(x^m - 1) * x^r`.
- Rings where a high-degree product can be split into a cyclic part and a low
  nilpotent or truncated part.

### General problem shape

The target product is represented through an auxiliary polynomial modulus with
two easy factors: a cyclic transform-friendly part and a monomial part that
captures low coefficients. Reconstruction combines both pieces and reduces back
to the original target ring.

### Candidate transformations

- CRT split between `x^m - 1` and `x^r`.
- Main cyclic NTT for the large factor.
- Truncated or direct multiplication for the low monomial factor.
- Time-shift or zero-skipping to avoid unnecessary work.
- Merge inverse CRT and target reduction into final stores.

### Platform-sensitive concerns

- The cyclic length `m` and low length `r` must be selected together with SIMD
  lane width, root availability, and memory layout.
- The low-factor code path can become highly parameter-specific.
- Reconstruction may be memory-bound if not fused with existing passes.
- Formal verification or generated proofs may be needed for aggressive
  zero-skipping and dropped terms.

### Modular arithmetic concerns

- The main cyclic transform and low direct path may have different range
  profiles.
- Crude or narrowing Barrett reductions can be useful but require
  modulus-specific proofs.
- Reconstruction constants must be valid modulo the selected coefficient
  modulus.
- Lazy reduction windows must include both CRT branches and final recombination.

### Validation checklist

- Prove the auxiliary factors are coprime in the implementation domain.
- Derive the reconstruction formula and final target reduction.
- Verify every skipped term or shifted zero by algebraic degree bounds.
- Track coefficient ranges independently for the cyclic and low branches.
- Compare against direct multiplication over all boundary coefficient cases.

### Warnings against overfitting to the examples

- The monomial factor length is not a portable tuning constant.
- Splitting off low coefficients only helps when the target reduction and degree
  bounds make that low part small.
- A more elegant algebraic split may still be slower if reconstruction adds a
  full extra memory pass.

## Recursive polynomial-matrix or inversion workload

### Typical examples

- Bernstein-Yang-style inversion implemented through `divstepx` and
  `jumpdivstep`.
- Polynomial `2x2` matrix-vector and matrix-matrix products inside inversion.
- NTRU Prime-like inverse computations over both large prime fields and `F_3`.

### General problem shape

The workload is not a single polynomial multiplication. It is a recursive
sequence of transition matrices and vector updates where multiplication sizes
vary by level and some outputs may be unnecessary. Transform reuse across matrix
products can dominate the cost model.

### Candidate transformations

- Radix-2 or radix-3 jumpdivstep decomposition.
- Keep transition matrices in transformed representation across multiple
  products.
- Reduced matrix products when only one entry or one vector component is needed.
- Size-specific multiplication kernels selected by recursion level.
- Combination of schoolbook, Karatsuba, Toom-Cook, Rader, Bruun, Good-Thomas,
  and Schoenhage variants by length.
- Unsaturated storage for divstep state when it improves vector packing.

### Platform-sensitive concerns

- The best multiplication kernel depends on its position in the recursion tree,
  not just on its length.
- Transforming inside a caller can avoid repeated forward transforms.
- Saturated, sheared, and unsaturated layouts affect SIMD occupancy and memory
  movement.
- Radix choice should account for step counts, vector width, and code size.

### Modular arithmetic concerns

- Divstep state updates and polynomial products may use different reduction
  formulas.
- `F_3` implementations can use bit-sliced arithmetic that has very different
  constraints from prime-field NTT code.
- Known-factor Montgomery or Barrett reductions can help transition matrix
  operations.
- Range proofs must cover recursive composition, not just one product.

### Validation checklist

- Verify equivalence of jumpdivstep output to the baseline divstep algorithm.
- Account for all transforms reused or avoided in the full recursion tree.
- Check that reduced matrix products still produce every value used later.
- Validate storage layout conversions between levels.
- Confirm constant-time control flow and memory access across recursion.

### Warnings against overfitting to the examples

- Inversion workloads should not be used as direct evidence for ordinary
  multiplication API design.
- A kernel with the best standalone multiplication time may be wrong inside a
  recursive matrix algorithm.
- Radix-3 jump strategies are parameter-sensitive and should not be assumed from
  one prime degree.

## Short polynomial multiplication leaf kernels

### Typical examples

- Base multiplication after incomplete NTT.
- Size-8, size-16, size-32, size-64, and size-128 kernels in transform or
  recursive algorithms.
- Weighted-convolution leaf kernels.
- Schoolbook, Karatsuba, Toom-Cook, or small TMVP kernels used at the bottom of
  larger decompositions.

### General problem shape

Large polynomial algorithms eventually bottom out in short products. These
kernels determine constant factors, register pressure, and reduction cadence.
The best leaf is often different from the best standalone multiplication
algorithm for the same length.

### Candidate transformations

- Schoolbook multiplication with delayed reduction.
- Batched schoolbook across SIMD lanes.
- Karatsuba or Toom-Cook for medium leaf sizes.
- Small NTTs or 2-NTTs when roots and weights make them cheap.
- TMVP or dualized leaf kernels when vector-by-scalar instructions are strong.
- Rader, Bruun, or Good-Thomas leaves for awkward small factors.

### Platform-sensitive concerns

- SIMD lane width determines whether coefficients are processed by polynomial,
  by coefficient position, or by batch.
- Widening multiply, narrowing store, and lane transpose costs often dominate
  arithmetic savings.
- Register pressure can force spills in aggressive Karatsuba or Toom leaves.
- Code size can matter more than a few cycles on embedded targets.

### Modular arithmetic concerns

- Leaf kernels often benefit from accumulating in wider lanes and reducing once.
- Lazy reduction bounds must include cross-terms in Karatsuba and Toom.
- Known constants in weighted convolution or root multiplication enable cheaper
  reductions.
- Signed coefficient conventions must be consistent with the parent transform or
  target ring reduction.

### Validation checklist

- Test leaf kernels against a simple reference for all boundary coefficient
  values where feasible.
- Track accumulator width and maximum absolute value before each reduction.
- Validate integration with parent transform scaling and coefficient order.
- Benchmark leaves inside the full algorithm, not only as isolated calls.
- Confirm constant-time behavior for all operand values.

### Warnings against overfitting to the examples

- The fastest leaf size in one paper is not a default cutoff for new rings.
- Arithmetic-operation counts miss spills, transposes, and load/store pressure.
- Specialized leaf kernels can reduce portability and should be justified by
  measured full-algorithm benefit.
