# Slothy and Scheme Optimization Implementation Prompts

Use these prompts as internal validation or handoff templates. Do not execute
them automatically. They are prompt shapes for future Codex runs.

## Prompt A: Add Slothy symbolic skill

```text
Create a new skill:

`.agents/skills/slothy-symbolic-asm-authoring/`

This skill prepares clean symbolic AArch64 Neon assembly for Slothy.
It must not run Slothy.
It must not hand-schedule final assembly.
It must not choose high-level algorithms.

Create:
- SKILL.md
- references/slothy-role-and-non-goals.md
- references/symbolic-register-conventions.md
- references/slothy-region-style.md
- references/macro-ra-unfold-workflow.md
- references/kernel-contract-to-symbolic-asm.md
- references/slothy-validation-after-run.md
- references/aarch64-neon-slothy-notes.md
- scripts/check-symbolic-asm.py
- scripts/check-slothy-region-size.py
- scripts/check-physical-reg-leaks.py
- scripts/make-slothy-driver.py
- assets/symbolic-kernel-template.S
- assets/slothy-driver-template.py
- assets/kernel-contract-template.yml

Use `slothy_and_ra` as the source of the symbolic register / RA workflow conventions.
```

## Prompt B: Modify scheme optimization scope

```text
Update `.agents/skills/lattice-scheme-optimization/`.

Focus only on:
- NTRU+ as NTRU-like / NTT-friendly NTRU-like
- HAETAE as Dilithium-like

Explicitly mark NTTRU as out of scope.

Add:
- references/families/ntru-like.md
- references/families/dilithium-like.md
- references/variants/ntruplus.md
- references/variants/haetae.md
- references/profiles/ring-profile-schema.md
- references/profiles/operation-dag-schema.md
- references/profiles/assembly-kernel-plan-schema.md
- assets/ring-profile-template.yml
- assets/operation-dag-template.yml
- assets/assembly-kernel-plan-template.yml

The workflow must be:
spec/repo extraction
-> ring profile
-> operation DAG
-> transform candidates
-> platform kernel plan
-> Slothy symbolic assembly handoff.
```

## Prompt C: Add handoff to AArch64 Neon skill

```text
Update `.agents/skills/aarch64-neon-lattice-polymul/`.

Add a Slothy handoff section.

When Slothy is requested:
- stop after instruction selection,
- do not over-schedule manually,
- output a kernel contract,
- use symbolic registers,
- hand off to `slothy-symbolic-asm-authoring`.

Add:
- references/slothy-handoff.md
```

## Prompt D: NTRU+ first symbolic kernel

```text
Use:
- `lattice-scheme-optimization`
- `aarch64-neon-lattice-polymul`
- `slothy-symbolic-asm-authoring`

Target: NTRU+
Parameter set: <parameter>
Repo commit: <commit>
Operation: first forward NTT micro-kernel
Platform: AArch64 Armv8/v9 Neon
Slothy: symbolic only

Do not implement whole polynomial multiplication.
Do not run Slothy.

Produce:
1. ring-profile.yml
2. operation-dag.yml
3. assembly-kernel-plan.yml
4. kernels/ntruplus_ntt_microkernel.sym.S
5. kernels/opt_ntruplus_ntt_microkernel.py
6. tests/test_ntruplus_ntt_microkernel.c
7. docs/ntruplus_ntt_microkernel_report.md
```

## Prompt E: HAETAE first symbolic kernel

```text
Use:
- `lattice-scheme-optimization`
- `aarch64-neon-lattice-polymul`
- `slothy-symbolic-asm-authoring`

Target: HAETAE
Parameter set: <HAETAE-120|180|260>
Repo commit: <commit>
Operation: NTT micro-kernel over q = 64513
Platform: AArch64 Armv8/v9 Neon
Slothy: symbolic only

Do not assume Dilithium constants.
Do not implement whole signing or verification.
Do not run Slothy.

Produce:
1. ring-profile.yml
2. operation-dag.yml
3. range-proof-obligations.md
4. assembly-kernel-plan.yml
5. kernels/haetae_ntt_microkernel.sym.S
6. kernels/opt_haetae_ntt_microkernel.py
7. tests/test_haetae_ntt_microkernel.c
8. docs/haetae_ntt_microkernel_report.md
```
