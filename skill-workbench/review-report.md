# Generated Skill Library Review Report

Review target:

- `generated-skills/lattice-polymul-core/`
- `generated-skills/aarch64-neon-lattice-polymul/`
- `generated-skills/cortex-m4-lattice-polymul/`
- `validation-tasks/`

## Summary

No blocking issues found. No corrective content changes were required.

The generated library is organized around new polynomial rings and parameter
sets. Existing schemes are consistently treated as examples, warnings, or
case-study regressions rather than as the main taxonomy.

## Checklist results

| Check | Result | Notes |
| --- | --- | --- |
| 1. Existing schemes treated as examples only | Pass | Scheme names appear in non-goal warnings, case-study references, and two required regression tasks. They are not the core organizing structure. |
| 2. Core skill handles new rings | Pass | Core workflow starts with ring intake and routes through coefficient ring, polynomial modulus, operation shape, ranges, embeddings, transforms, and validation. |
| 3. Neon skill covers Armv8-A/v9-A AArch64 Advanced SIMD / Neon | Pass | `SKILL.md`, platform model, feature policy, and case-study references explicitly target AArch64 Armv8-A/v9-A Advanced SIMD / Neon. |
| 4. Neon skill avoids SVE/SVE2/SME unless requested | Pass | Non-goals and references explicitly exclude SVE, SVE2, and SME unless explicitly requested; the feature checker warns on those tokens. |
| 5. Cortex-M4 skill avoids Neon lane-layout assumptions | Pass | Cortex-M4 references state scalar Armv7E-M/M4 scope and warn against importing AArch64 Neon lane-layout or vector-register rules. |
| 6. Rules have preconditions and validation requirements | Pass | Static audit found 64 `## Rule:` blocks, all with `When to use`, `Preconditions`, instruction/layout or arithmetic pattern, range/correctness requirements, validation checklist, and common mistakes. |
| 7. Long paper summaries avoided | Pass | Generated skill files and references are operational; paper-specific material is confined to examples/case-study warnings. |
| 8. References are operational, not narrative | Pass | References are written as workflows, decision criteria, checklists, and validation requirements. |
| 9. Scripts are conservative and warning-only | Pass | Platform scripts are static checkers, document warning-only behavior, do not rewrite code, and return success even when warnings are emitted. |
| 10. Validation tasks are based on new rings, not only existing schemes | Pass | Five tasks use new or synthetic rings/decisions; two existing-scheme tasks are explicitly required case-study regressions. |

## Findings

No findings requiring fixes.

## Fixes applied

None. The review did not identify a concrete issue requiring changes to generated
skills, references, scripts, assets, or validation tasks.

## Residual risks

- The static checkers are intentionally heuristic. They can flag false positives
  and cannot prove constant-time behavior.
- The generated skills have not been forward-tested by an independent agent on
  the validation tasks.
- The references are operational guidance, not formal proofs. Actual
  implementations still need ring-specific range proofs, reference tests, and
  platform-specific benchmarking.

## Suggested next validation

Run one validation task per skill with a fresh agent or fresh context:

1. Core: `validation-tasks/02-aarch64-neon-new-prime-degree-non-power-of-two.md`
2. AArch64 Neon: `validation-tasks/01-aarch64-neon-new-ntt-negacyclic.md`
3. Cortex-M4: `validation-tasks/03-cortex-m4-new-power-of-two-coefficient-ring.md`
