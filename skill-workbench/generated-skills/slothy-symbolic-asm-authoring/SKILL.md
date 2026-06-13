---
name: slothy-symbolic-asm-authoring
description: Prepare clean symbolic AArch64 Neon assembly kernels for Slothy from an existing kernel contract. Use this skill after algorithm, layout, instruction selection, range contracts, constant contracts, and memory contracts have been planned. It emits symbolic assembly, Slothy region structure, driver/config templates, and post-run validation guidance. It does not run Slothy, choose the high-level algorithm, or hand-schedule final assembly.
---

# Slothy Symbolic Assembly Authoring

## Trigger conditions

Use this skill when the user asks for Slothy-ready symbolic AArch64 Neon
assembly, symbolic registers, Slothy region labels, register-allocation
workflow, window optimization workflow, macro RA/unfold workflow, or a Slothy
driver template.

Use it after `aarch64-neon-lattice-polymul` has selected the instruction
sequence and produced a kernel contract.

## Non-goals

- Do not choose NTT vs Toom-Cook vs TMVP here.
- Do not choose Montgomery vs Barrett here.
- Do not change instruction selection unless the kernel contract asks for it.
- Do not use physical vector registers in the symbolic source except where the
  contract explicitly reserves them.
- Do not run Slothy or claim Slothy output is correct.
- Do not produce final hand-scheduled assembly.

## Workflow

1. Read the kernel contract.
2. Read `references/slothy-role-and-non-goals.md`.
3. Read `references/symbolic-register-conventions.md` and
   `references/slothy-region-style.md`.
4. Convert the contract to symbolic assembly using
   `references/kernel-contract-to-symbolic-asm.md`.
5. Choose the Slothy workflow from region size and structure: one-pass,
   RA-then-window-opt, or macro RA/unfold/window-opt.
6. If the region is medium or large, read
   `references/macro-ra-unfold-workflow.md`.
7. For AArch64 Neon details, read `references/aarch64-neon-slothy-notes.md`.
8. For driver output, read `references/slothy-driver-template.md`.
9. Before handoff, read `references/symbolic-kernel-quality-checklist.md`.
10. Emit symbolic `.S`, a driver template, and post-run validation instructions.
11. Tell the user to run Slothy externally and validate with
   `references/slothy-validation-after-run.md`.

## References to read first

- Always read `references/slothy-role-and-non-goals.md`.
- For symbolic source style, read
  `references/symbolic-register-conventions.md`.
- For region labels and sizing, read `references/slothy-region-style.md`.
- Before delivering symbolic assembly, read
  `references/symbolic-kernel-quality-checklist.md`.

## Assets and scripts

- Use `assets/kernel-contract-template.yml` for new kernel contracts.
- Use `assets/symbolic-kernel-template.S` for symbolic source skeletons.
- Use `assets/slothy-driver-template.py` or
  `scripts/make-slothy-driver.py` for a driver draft.
- Use static checkers before handing source to the user:
  `scripts/check-symbolic-asm.py`,
  `scripts/check-slothy-region-size.py`, and
  `scripts/check-physical-reg-leaks.py`.

## Validation expectations

Symbolic output must preserve the instruction-selection DAG, data dependencies,
memory contract, constant contract, range contract, ABI/reserved-register policy,
and Slothy region boundaries. Post-Slothy output must be assembled, tested
against reference behavior, checked for constant-time assumptions, and
benchmarked only after correctness passes.
