# Evidence Map for Lattice Polynomial Multiplication Core References

This file maps engineering rule candidates from `paper-notes/*.md` and
`paper-notes/archetypes.md` to planned reference files for the future
`lattice-polymul-core` skill.

This is not a final skill file. It is an evidence routing artifact.

Scope constraint: named schemes are case studies only. Kyber, Dilithium, NTRU,
NTRU Prime, Saber, and related implementations may appear as examples, but they
must not define the main structure of the future skill.

## Source ids

- `software-implementations-of-polynomial-2026`
- `survey-polymul-lattice-2024`
- `new-trick-polymul-2025`
- `neon-ntt-2021`
- `jumping-by-inverse-2024`

## Accepted generalized rule candidates

### R001 - Intake starts from ring, workload, and platform, not scheme name

- Rule name: Intake starts from ring, workload, and platform, not scheme name.
- Target skill: `lattice-polymul-core`.
- Target reference file: `new-ring-intake.md`.
- Source ids: `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`, `new-trick-polymul-2025`, `neon-ntt-2021`, `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from the dissertation/router and survey taxonomy; secondary evidence from all implementation case studies.
- Generalized rule: For a new polynomial multiplication target, first identify coefficient ring, polynomial modulus, operand distribution, operation shape, required API representation, and platform before selecting a multiplication technique.
- Preconditions: The target ring and operation are specified well enough to state `q` or coefficient ring, `g(x)`, maximum input ranges, expected product shape, and target platform.
- Validation checklist: Record coefficient ring; record polynomial modulus; record operation type; record operand reuse; record whether exact or rounded output is required; record platform SIMD/register/memory constraints; record constant-time requirements.
- Do-not-generalize cases: Do not infer these fields from a scheme name; do not use Kyber, Dilithium, NTRU, NTRU Prime, or Saber as default templates for unrelated rings.
- Confidence: high.

### R002 - Choose transforms from algebraic preconditions before performance tuning

- Rule name: Choose transforms from algebraic preconditions before performance tuning.
- Target skill: `lattice-polymul-core`.
- Target reference file: `transform-decision-tree.md`.
- Source ids: `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`, `neon-ntt-2021`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from survey/dissertation transform taxonomy; secondary evidence from NEON NTT, new-trick, and jumpdivstep implementation decisions.
- Generalized rule: Select NTT, incomplete NTT, mixed-radix, CRT embedding, Toeplitz, Karatsuba, Toom-Cook, or schoolbook only after checking roots, invertibility, modulus shape, degree structure, and output reconstruction.
- Preconditions: Candidate coefficient ring, polynomial modulus, transform length, and required roots or evaluation points are known.
- Validation checklist: Prove roots or evaluation points exist; prove inverse scaling exists; prove the transform domain represents the target product; prove reconstruction to the target ring; compare against a direct reference.
- Do-not-generalize cases: Do not choose an NTT because a named scheme uses one; do not apply Rader, Good-Thomas, or Bruun without checking factorization and permutation cost.
- Confidence: high.

### R003 - Native NTT is preferred only when roots, scaling, and reductions are favorable

- Rule name: Native NTT requires favorable roots, scaling, and reductions.
- Target skill: `lattice-polymul-core`.
- Target reference file: `transform-decision-tree.md`.
- Source ids: `neon-ntt-2021`, `survey-polymul-lattice-2024`, `software-implementations-of-polynomial-2026`.
- Primary vs secondary evidence: primary evidence from NEON NTT and transform taxonomies; secondary evidence from other notes that route around non-NTT-friendly rings.
- Generalized rule: Use a native NTT when the coefficient ring supports the required root orders and inverse lengths, and when modular multiplication/reduction is efficient on the target platform.
- Preconditions: The target polynomial modulus can be represented by the chosen cyclic or negacyclic transform, and the coefficient ring supports the transform constants.
- Validation checklist: Verify root order; verify inverse length; verify cyclic/negacyclic convention; verify pointwise multiplication domain; verify range bounds; measure transform, pointwise multiply, inverse transform, and conversion costs.
- Do-not-generalize cases: Do not assume a power-of-two polynomial degree is sufficient; do not assume an odd prime modulus is sufficient; do not ignore reduction cost.
- Confidence: high.

### R004 - Incomplete NTT is a representation choice, not a universal optimization

- Rule name: Incomplete NTT requires a cheap residual multiplication model.
- Target skill: `lattice-polymul-core`.
- Target reference file: `transform-decision-tree.md`.
- Source ids: `neon-ntt-2021`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from NEON NTT case studies; secondary evidence from survey/dissertation taxonomy.
- Generalized rule: Stop an NTT early only when residual base-ring multiplication is cheaper than additional transform layers, permutations, and root multiplications in the full caller context.
- Preconditions: A residual base ring is defined, a base multiplication kernel exists or can be derived, and the transform cutoff preserves correctness for the target modulus.
- Validation checklist: Prove incomplete transform plus residual multiplication equals target multiplication; derive base-ring constants; benchmark residual multiplication in context; include representation conversion and cache costs.
- Do-not-generalize cases: Do not apply a cutoff from one parameter set to another; do not use incomplete NTT just because a case study did.
- Confidence: high.

### R005 - Mixed-radix transforms must be selected by factorization and permutation cost

- Rule name: Mixed-radix transforms require factorization and permutation accounting.
- Target skill: `lattice-polymul-core`.
- Target reference file: `transform-decision-tree.md`.
- Source ids: `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from survey/dissertation and new-trick mixed-radix construction; secondary evidence from jumpdivstep multiplication-library choices.
- Generalized rule: Consider Good-Thomas, Cooley-Tukey, Rader, truncated Rader, Bruun, and related decompositions when transform length factorization and data layout jointly support them.
- Preconditions: Candidate transform length factorization is known, root orders exist, and permutation/index mappings can be implemented efficiently.
- Validation checklist: Document factorization; verify root orders for each factor; derive index mapping; count shuffles/permutations; verify inverse scaling; compare full transform cost against alternatives.
- Do-not-generalize cases: Do not optimize only multiplication count; do not assume small odd factors are cheap on SIMD; do not copy a Good-Thomas split from a paper without checking vector layout.
- Confidence: high.

### R006 - Auxiliary polynomial modulus or embedding is valid only with injectivity and reconstruction proof

- Rule name: Auxiliary polynomial embedding requires injectivity and reconstruction proof.
- Target skill: `lattice-polymul-core`.
- Target reference file: `coefficient-ring-embedding.md`.
- Source ids: `new-trick-polymul-2025`, `survey-polymul-lattice-2024`, `software-implementations-of-polynomial-2026`.
- Primary vs secondary evidence: primary evidence from new-trick auxiliary CRT construction; secondary evidence from survey/dissertation embedding taxonomy.
- Generalized rule: For a non-transform-friendly target polynomial modulus, an auxiliary polynomial modulus may be used only if the product embeds injectively and reconstruction to the target quotient is explicit.
- Preconditions: Target modulus, input degree bounds, product degree bounds, auxiliary modulus, and reconstruction map are specified.
- Validation checklist: Prove input-product injectivity; prove auxiliary factors are valid; derive reconstruction; derive final target reduction; test against direct multiplication over boundary inputs.
- Do-not-generalize cases: Do not generalize numeric auxiliary lengths such as a case-study cyclic length or monomial length; do not use an auxiliary ring merely because it admits a fast NTT.
- Confidence: medium.

### R007 - Coefficient switching is an engineering tradeoff, not a default

- Rule name: Coefficient switching requires capacity, roots, and conversion accounting.
- Target skill: `lattice-polymul-core`.
- Target reference file: `coefficient-ring-embedding.md`.
- Source ids: `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`, `neon-ntt-2021`, `new-trick-polymul-2025`.
- Primary vs secondary evidence: primary evidence from survey/dissertation coefficient-switching taxonomy and NEON NTT Saber-style example; secondary evidence from new-trick modulus-specific arithmetic.
- Generalized rule: Switch coefficient rings only when the auxiliary ring has enough capacity for the product, supports the required transform, and conversion/reconstruction costs are justified.
- Preconditions: Native coefficient range, product coefficient bound, auxiliary modulus or RNS set, transform requirements, and output mapping are known.
- Validation checklist: Prove exact reconstruction or bounded rounding; verify roots in the auxiliary modulus; verify conversion into and out of the auxiliary ring; benchmark conversion cost; test adversarial coefficient ranges.
- Do-not-generalize cases: Do not assume power-of-two native moduli should always switch to an odd NTT modulus; do not reuse a case-study auxiliary modulus for a different coefficient range.
- Confidence: high.

### R008 - Power-of-two coefficient rings need a native-vs-auxiliary decision

- Rule name: Power-of-two coefficient rings need native-vs-auxiliary analysis.
- Target skill: `lattice-polymul-core`.
- Target reference file: `coefficient-ring-embedding.md`.
- Source ids: `survey-polymul-lattice-2024`, `software-implementations-of-polynomial-2026`, `neon-ntt-2021`.
- Primary vs secondary evidence: primary evidence from survey/dissertation taxonomy; secondary evidence from NEON NTT power-of-two coefficient modulus case study.
- Generalized rule: For `Z/(2^k)` coefficient rings, compare native direct or recursive multiplication against coefficient switching before selecting an NTT-based implementation.
- Preconditions: Native output convention modulo `2^k`, coefficient bounds, product bounds, and platform word/lane widths are known.
- Validation checklist: Check native intermediate widths; check bitmask or truncation behavior; prove auxiliary modulus capacity if switching; compare native and auxiliary full-pipeline costs.
- Do-not-generalize cases: Do not assume a power-of-two modulus has useful roots; do not assume coefficient switching is faster than native arithmetic.
- Confidence: medium.

### R009 - Prime-degree non-power-of-two rings should be routed through shape, not name

- Rule name: Prime-degree non-power-of-two rings require shape-specific routing.
- Target skill: `lattice-polymul-core`.
- Target reference file: `polynomial-moduli-techniques.md`.
- Source ids: `new-trick-polymul-2025`, `jumping-by-inverse-2024`, `survey-polymul-lattice-2024`, `software-implementations-of-polynomial-2026`.
- Primary vs secondary evidence: primary evidence from new-trick and jumpdivstep non-power-of-two case studies; secondary evidence from survey/dissertation transform taxonomy.
- Generalized rule: For prime-degree or otherwise awkward polynomial moduli, compare direct recursive multiplication, auxiliary CRT embedding, mixed-radix transforms, and coefficient switching using the target modulus shape and operation.
- Preconditions: Polynomial modulus shape, degree, product degree bound, available coefficient-ring roots, and operation workload are known.
- Validation checklist: Derive target reduction; evaluate whether `g(x)` can embed into a cyclic/cyclotomic auxiliary; check Rader or mixed-radix applicability; prove reconstruction; benchmark against direct recursion.
- Do-not-generalize cases: Do not infer that every prime-degree trinomial should use the new-trick auxiliary split; do not infer every NTRU Prime-like ring should use the same jumpdivstep multiplication choices.
- Confidence: medium.

### R010 - Polynomial modulus shape controls reduction and transform candidates

- Rule name: Polynomial modulus shape controls reduction and transform candidates.
- Target skill: `lattice-polymul-core`.
- Target reference file: `polynomial-moduli-techniques.md`.
- Source ids: `survey-polymul-lattice-2024`, `software-implementations-of-polynomial-2026`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from survey/dissertation taxonomy; secondary evidence from case studies with negacyclic, cyclic, trinomial, and auxiliary moduli.
- Generalized rule: Classify `g(x)` before selecting code: binomial cyclic, binomial negacyclic, trinomial, cyclotomic, composed, or auxiliary/embedded shapes have different reduction and transform opportunities.
- Preconditions: The polynomial modulus is explicit and the implementation knows whether multiplication is native in that quotient or temporarily embedded elsewhere.
- Validation checklist: Classify `g(x)`; derive reduction identities; check whether `g(x)` divides or maps into `x^m - 1` or `x^m + 1`; verify output degree and coefficient convention.
- Do-not-generalize cases: Do not treat a temporary cyclic auxiliary factor as proof that the target ring itself is cyclic.
- Confidence: high.

### R011 - Toeplitz/TMVP techniques require operand-shape and ISA support

- Rule name: Toeplitz matrix-vector products require operand-shape and ISA support.
- Target skill: `lattice-polymul-core`.
- Target reference file: `polynomial-moduli-techniques.md`.
- Source ids: `survey-polymul-lattice-2024`, `software-implementations-of-polynomial-2026`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from survey/dissertation TMVP taxonomy and new-trick leaf kernels; secondary evidence from jumpdivstep multiplication-library context.
- Generalized rule: Use Toeplitz or transposed matrix-vector formulations when polynomial multiplication naturally exposes repeated structured dot products and the target ISA handles vector-by-scalar or broadcast patterns efficiently.
- Preconditions: A Toeplitz representation of the target or residual product is derived, operand reuse or structure exists, and platform vector-by-scalar costs are known.
- Validation checklist: Derive Toeplitz matrix from `g(x)` or residual multiplication; track dot-product ranges; compare vector-by-scalar and vector-by-vector layouts; test against direct multiplication.
- Do-not-generalize cases: Do not assume TMVP beats NTT for dense arbitrary products; do not assume NEON scalar-lane advantages transfer to other SIMD ISAs.
- Confidence: medium.

### R012 - Short polynomial leaf kernels must be chosen in caller context

- Rule name: Short leaf kernels must be selected in caller context.
- Target skill: `lattice-polymul-core`.
- Target reference file: `polynomial-moduli-techniques.md`.
- Source ids: `new-trick-polymul-2025`, `jumping-by-inverse-2024`, `neon-ntt-2021`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from new-trick leaf kernels, jumpdivstep length-specific multiplication, and NEON incomplete NTT base multiplication; secondary evidence from survey/dissertation taxonomy.
- Generalized rule: Select schoolbook, Karatsuba, Toom-Cook, small NTT, TMVP, Rader, or Bruun leaf kernels by their role inside the full transform or recursion tree, not by standalone operation count.
- Preconditions: Parent algorithm, leaf length, coefficient range, platform vector layout, and caller reduction schedule are known.
- Validation checklist: Benchmark leaves inside the caller; track accumulator ranges; check register pressure and spills; verify integration with parent scaling and coefficient order.
- Do-not-generalize cases: Do not reuse cutoff sizes from a paper without re-evaluating the new parameter set and platform.
- Confidence: high.

### R013 - Modular multiplication must distinguish known-factor, unknown-factor, and accumulation cases

- Rule name: Modular multiplication class determines reduction strategy.
- Target skill: `lattice-polymul-core`.
- Target reference file: `modular-arithmetic-model.md`.
- Source ids: `neon-ntt-2021`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from implementation notes on NEON reductions, new-trick Barrett variants, and jumpdivstep Montgomery/Barrett use; secondary evidence from survey/dissertation taxonomy.
- Generalized rule: Model modular arithmetic separately for multiplication by known constants, multiplication of two unknown coefficients, and accumulated products before selecting Barrett, Montgomery, Plantard, or custom reductions.
- Preconditions: Operand classes, coefficient ranges, modulus, lane width, and available high-half or rounding multiply instructions are known.
- Validation checklist: Classify each product site; derive range before and after reduction; choose reduction per site; verify constants; test boundary inputs; inspect generated instruction sequence if platform-specific.
- Do-not-generalize cases: Do not use a known-factor formula at an unknown-factor site; do not copy modulus-specific Barrett constants across moduli.
- Confidence: high.

### R014 - Lazy reduction requires an explicit range proof

- Rule name: Lazy reduction requires explicit range proof.
- Target skill: `lattice-polymul-core`.
- Target reference file: `range-proof-template.md`.
- Source ids: `new-trick-polymul-2025`, `neon-ntt-2021`, `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from all implementation notes where lazy reduction or range-sensitive reductions appear; secondary evidence from survey/dissertation modular arithmetic taxonomy.
- Generalized rule: Any delayed reduction, widened accumulation, or narrowed store must have a coefficient range proof tied to the exact operation sequence.
- Preconditions: Input coefficient bounds, operation order, reduction points, lane widths, and signedness conventions are known.
- Validation checklist: State input bounds; state every arithmetic step; bound each intermediate; bound final value before storage; check signed/unsigned casts; include target-specific narrowing behavior.
- Do-not-generalize cases: Do not trust informal "small enough" claims from one parameter set; do not assume compiler integer behavior is harmless without checking types.
- Confidence: high.

### R015 - Reduction method selection is modulus- and platform-dependent

- Rule name: Select Barrett, Montgomery, Plantard, or custom reduction from modulus and ISA.
- Target skill: `lattice-polymul-core`.
- Target reference file: `modular-arithmetic-model.md`.
- Source ids: `neon-ntt-2021`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from NEON NTT modular arithmetic, new-trick Barrett variants, and jumpdivstep Montgomery/Barrett usage; secondary evidence from survey/dissertation taxonomy.
- Generalized rule: Reduction formulas should be selected by modulus bit size, constant availability, target instruction set, and range budget rather than by the scheme that originally used them.
- Preconditions: Modulus, product bounds, instruction costs, and constant-time constraints are known.
- Validation checklist: Derive constants; prove reduction error bound; confirm final canonical or bounded range; compare instruction sequence and latency; test boundary products.
- Do-not-generalize cases: Do not generalize q-specific "crude" or "narrowing" Barrett formulas; do not assume Montgomery is best on every platform.
- Confidence: high.

### R016 - Vectorization strategy must account for permutation cost, not only arithmetic count

- Rule name: Vectorization strategy must price permutations and layout.
- Target skill: `lattice-polymul-core`.
- Target reference file: `vectorization-and-permutation-framework.md`.
- Source ids: `neon-ntt-2021`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from NEON NTT layer scheduling and new-trick data movement reductions; secondary evidence from jumpdivstep storage layouts and survey/dissertation platform taxonomy.
- Generalized rule: Evaluate vectorization by lane packing, register pressure, load/store traffic, shuffle/permutation count, and pipeline pressure in addition to multiplication/addition counts.
- Preconditions: Target ISA, vector length, register count, memory layout, and transform or recursion schedule are known.
- Validation checklist: Map coefficient layout to lanes; identify transposes and cross-lane permutations; count live registers; check spills; account for loads/stores; compare alternative layouts in full kernels.
- Do-not-generalize cases: Do not copy NEON-specific layouts to AVX2 or Cortex-M4; do not infer performance from scalar operation counts.
- Confidence: high.

### R017 - Fuse transform layers only until register and permutation limits dominate

- Rule name: Layer fusion is bounded by registers, shuffles, and pipeline pressure.
- Target skill: `lattice-polymul-core`.
- Target reference file: `vectorization-and-permutation-framework.md`.
- Source ids: `neon-ntt-2021`, `new-trick-polymul-2025`, `software-implementations-of-polynomial-2026`.
- Primary vs secondary evidence: primary evidence from NEON NTT multi-layer butterflies and new-trick implementation scheduling; secondary evidence from dissertation platform taxonomy.
- Generalized rule: Fuse adjacent transform layers when it reduces memory traffic and root loads, but stop when live values, lane crossings, or instruction-port pressure outweigh the benefit.
- Preconditions: Transform graph, layer root schedule, vector register budget, and ISA shuffle capabilities are known.
- Validation checklist: Count live coefficients and twiddles; count required vector registers; identify first cross-lane layer; inspect schedule for spills; benchmark fused and unfused variants.
- Do-not-generalize cases: Do not assume a four-layer NEON pattern applies to other ISAs or transform lengths.
- Confidence: medium.

### R018 - Cache transformed operands only when reuse outweighs representation cost

- Rule name: Transformed operand caching requires reuse and representation accounting.
- Target skill: `lattice-polymul-core`.
- Target reference file: `vectorization-and-permutation-framework.md`.
- Source ids: `neon-ntt-2021`, `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from NEON asymmetric multiplication and jumpdivstep transformed transition matrices; secondary evidence from survey/dissertation taxonomy.
- Generalized rule: Store operands in transformed or expanded representations only when repeated multiplication reuses them enough to pay for extra memory and conversion cost.
- Preconditions: Operation graph, operand reuse count, representation size, cache behavior, and API ownership of transformed state are known.
- Validation checklist: Count reuse; estimate extra memory; include conversion cost; check cache residency; define representation invariant; verify equivalence to canonical input.
- Do-not-generalize cases: Do not expose precomputed representations by default; do not cache for one-shot products.
- Confidence: high.

### R019 - Recursive polynomial-matrix workloads need their own multiplication model

- Rule name: Recursive polynomial-matrix workloads are not ordinary product calls.
- Target skill: `lattice-polymul-core`.
- Target reference file: `transform-decision-tree.md`.
- Source ids: `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from jumpdivstep polynomial matrix implementation; secondary evidence from survey/dissertation multiplication taxonomy.
- Generalized rule: For inversion or recursive matrix algorithms, choose multiplication routines by transform reuse, reduced outputs, recursion-level sizes, and state layout rather than by a single polynomial-product benchmark.
- Preconditions: The workload includes polynomial matrix-vector or matrix-matrix operations, recursion levels, or partial-output products.
- Validation checklist: Draw the recursion tree; identify products by size and output use; count transforms reused; verify reduced products preserve needed entries; benchmark the complete workload.
- Do-not-generalize cases: Do not use inversion-specific choices as rules for ordinary multiplication; do not assume radix choices transfer to unrelated degrees.
- Confidence: medium.

### R020 - Correctness proof must cover representation changes, not only final outputs

- Rule name: Correctness proof must cover all representation changes.
- Target skill: `lattice-polymul-core`.
- Target reference file: `correctness-and-constant-time.md`.
- Source ids: `new-trick-polymul-2025`, `neon-ntt-2021`, `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`.
- Primary vs secondary evidence: primary evidence from implementation papers with transforms, embeddings, cached states, and verified arithmetic; secondary evidence from survey/dissertation taxonomy.
- Generalized rule: Every implementation should document the map from canonical input to internal representation, through computation, and back to canonical output.
- Preconditions: The implementation changes representation by transform, embedding, coefficient switch, caching, storage layout, or truncation.
- Validation checklist: Define canonical representation; define internal representation; prove forward map; prove internal operation; prove inverse map; compare against reference implementation; include boundary tests.
- Do-not-generalize cases: Do not treat passing random tests as proof for embeddings or coefficient switching; do not skip representation invariants for precomputed operands.
- Confidence: high.

### R021 - Constant-time review must include memory layout and arithmetic reductions

- Rule name: Constant-time review includes arithmetic and memory behavior.
- Target skill: `lattice-polymul-core`.
- Target reference file: `correctness-and-constant-time.md`.
- Source ids: `neon-ntt-2021`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`.
- Primary vs secondary evidence: primary evidence from implementation-focused sources; secondary evidence from survey/dissertation context.
- Generalized rule: Constant-time validation must cover branch behavior, table access, coefficient-dependent memory access, modular correction, and compiler-visible integer operations.
- Preconditions: The implementation will handle secret-dependent coefficients or operands.
- Validation checklist: Check branches; check table indices; check memory access patterns; check conditional reductions; check signed overflow assumptions; inspect compiler output for critical kernels when needed.
- Do-not-generalize cases: Do not assume a mathematically fixed transform is constant-time if table layout or correction loops depend on values.
- Confidence: high.

### R022 - Benchmarking must include conversions and caller workload

- Rule name: Benchmark full workload, not isolated attractive kernels.
- Target skill: `lattice-polymul-core`.
- Target reference file: `correctness-and-constant-time.md`.
- Source ids: `neon-ntt-2021`, `new-trick-polymul-2025`, `jumping-by-inverse-2024`, `software-implementations-of-polynomial-2026`.
- Primary vs secondary evidence: primary evidence from implementation papers with full-kernel benchmarking and caveats about common operations; secondary evidence from dissertation benchmarking context.
- Generalized rule: Compare implementations using the full operation path, including conversions, precomputation, reductions, matrix/vector callers, and benchmark harness overhead.
- Preconditions: There are at least two implementation strategies to compare.
- Validation checklist: Define benchmarked operation; include conversions; include precomputation or amortize it explicitly; exclude unrelated protocol hashing when comparing polynomial multiplication; report compiler, flags, platform, and measurement method.
- Do-not-generalize cases: Do not compare standalone NTT time to full direct multiplication; do not compare protocol-level cycle counts without isolating common non-polynomial costs.
- Confidence: high.

### R023 - Formal or machine-checked range verification is recommended for aggressive arithmetic

- Rule name: Aggressive arithmetic should get machine-checkable range evidence.
- Target skill: `lattice-polymul-core`.
- Target reference file: `range-proof-template.md`.
- Source ids: `new-trick-polymul-2025`, `neon-ntt-2021`, `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from new-trick CryptoLine-style verification and range-sensitive implementation papers; secondary evidence from NEON and jumpdivstep arithmetic constraints.
- Generalized rule: When an implementation uses non-obvious lazy reduction, narrowed reductions, skipped terms, hand-scheduled assembly, or merged CRT/reduction stores, prefer a machine-checkable proof or explicit symbolic range derivation.
- Preconditions: Arithmetic correctness depends on tight bounds or non-obvious equivalence transformations.
- Validation checklist: Write symbolic preconditions; state every range invariant; verify no overflow; verify final equivalence to reference operation; keep proof tied to exact code or pseudocode.
- Do-not-generalize cases: Do not require formal verification for every simple reference implementation; do not accept a proof for one parameter set as proof for another.
- Confidence: medium.

### R024 - Case studies should be indexed by archetype, not by scheme hierarchy

- Rule name: Case studies are examples under archetypes, not the main taxonomy.
- Target skill: `lattice-polymul-core`.
- Target reference file: `case-studies/README.md`.
- Source ids: `software-implementations-of-polynomial-2026`, `survey-polymul-lattice-2024`, `new-trick-polymul-2025`, `neon-ntt-2021`, `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from the workbench design requirement and archetype synthesis; secondary evidence from all scheme-specific examples.
- Generalized rule: Put named schemes under archetypes such as NTT-friendly power-of-two ring, incomplete-NTT ring, non-power-of-two prime-degree ring, coefficient-switching implementation, TMVP implementation, or recursive inversion workload.
- Preconditions: A case-study section is needed for orientation or examples.
- Validation checklist: Ensure headings are archetypes; ensure scheme names appear only as examples; ensure each example states why it does or does not generalize.
- Do-not-generalize cases: Do not create top-level sections named primarily after Kyber, Dilithium, NTRU, NTRU Prime, or Saber.
- Confidence: high.

## Case-study-only or low-transfer observations

These observations may be useful in `case-studies/README.md`, but should not be
promoted to general rules without new evidence for the target ring.

### C001 - Specific named-scheme transform cutoffs

- Rule name: Specific named-scheme transform cutoffs are case-study-only.
- Target skill: `lattice-polymul-core`.
- Target reference file: `case-studies/README.md`.
- Source ids: `neon-ntt-2021`.
- Primary vs secondary evidence: primary evidence from NEON NTT implementation case studies; no broad secondary evidence for fixed cutoffs.
- Generalized rule: No generalized rule accepted.
- Preconditions: Only cite as an example when discussing incomplete NTT or layer-fusion decisions.
- Validation checklist: If reused, recompute root availability, base-ring multiplication, vector layout, and full workload cost for the new ring.
- Do-not-generalize cases: Do not copy Kyber, Dilithium, or Saber transform depth choices into new parameter sets.
- Confidence: high.

### C002 - New-trick numeric auxiliary lengths and modulus constants

- Rule name: New-trick numeric constants are case-study-only.
- Target skill: `lattice-polymul-core`.
- Target reference file: `case-studies/README.md`.
- Source ids: `new-trick-polymul-2025`.
- Primary vs secondary evidence: primary evidence from one implementation paper; secondary evidence supports the general idea of embeddings, not these constants.
- Generalized rule: No generalized rule accepted for the numeric constants.
- Preconditions: Only cite when illustrating auxiliary CRT and monomial-factor embedding.
- Validation checklist: For a new ring, derive fresh auxiliary lengths, factorization, roots, zero patterns, and reconstruction formula.
- Do-not-generalize cases: Do not reuse case-study values such as the cyclic length, low monomial length, or modulus-specific Barrett constants.
- Confidence: high.

### C003 - NTRU Prime inversion storage and radix choices

- Rule name: NTRU Prime inversion storage and radix choices are case-study-only unless the workload matches.
- Target skill: `lattice-polymul-core`.
- Target reference file: `case-studies/README.md`.
- Source ids: `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from one inversion implementation; secondary evidence supports recursive multiplication libraries, not exact radix/storage choices.
- Generalized rule: No generalized rule accepted for exact storage or radix parameters.
- Preconditions: Only cite for polynomial-matrix inversion workloads with similar divstep or jumpdivstep structure.
- Validation checklist: Rebuild recursion tree; recompute product sizes; compare saturated, sheared, and unsaturated layouts; prove reduced products preserve required outputs.
- Do-not-generalize cases: Do not apply F3 bit-slicing, radix-3 jump choices, or exact storage layout to ordinary multiplication.
- Confidence: high.

### C004 - Scheme-specific operand distributions

- Rule name: Scheme-specific operand distributions are case-study-only.
- Target skill: `lattice-polymul-core`.
- Target reference file: `case-studies/README.md`.
- Source ids: `survey-polymul-lattice-2024`, `software-implementations-of-polynomial-2026`, `neon-ntt-2021`, `jumping-by-inverse-2024`.
- Primary vs secondary evidence: primary evidence from survey/dissertation and implementation examples; secondary evidence from archetype synthesis.
- Generalized rule: No generalized rule accepted for a named distribution.
- Preconditions: Only cite if the new target explicitly has the same operand distribution and output convention.
- Validation checklist: State operand ranges; state sparsity or ternary constraints; state whether both operands are arbitrary dense polynomials; validate worst-case and sampled cases separately.
- Do-not-generalize cases: Do not optimize for small secrets, ternary coefficients, or public-matrix reuse unless the new operation actually has those properties.
- Confidence: high.
