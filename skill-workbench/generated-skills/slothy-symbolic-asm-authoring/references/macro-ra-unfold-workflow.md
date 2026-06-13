# Macro RA / Unfold / Window Optimization Workflow

Use this reference when a symbolic AArch64 Neon region is too large for a simple
one-pass Slothy solve.

Source basis: `pinhaocrypto/slothy_and_ra` demonstrates three workflows:
allocate+optimize together, allocate first then window-optimize, and macro
RA/unfold/window-optimize using a vendored Slothy checkout.

## Rule: Workflow A, allocate and optimize together

### When to use

Use for small kernels.

### Preconditions

- Region is ideally fewer than 50 instructions.
- Live ranges are simple.
- Solver time is expected to be seconds to minutes.

### Authoring pattern

- Use symbolic vector temporaries.
- Enable allocation and scheduling in one pass.
- Disable spills unless the contract explicitly permits them.

### Range/correctness requirements

- Reordering must preserve memory order and arithmetic dependencies.

### Validation checklist

- Compare symbolic source to `.opt.s`.
- Confirm emitted instructions use concrete registers.
- Confirm instruction order may change.
- Run kernel tests.

### Common mistakes

- Using one-pass solve on a medium region that should be split.
- Allowing spills accidentally.
- Treating exact physical register choices as stable.

## Rule: Workflow B, allocate first then window-optimize

### When to use

Use for medium kernels such as 50 to 150 instructions.

### Preconditions

- One-pass allocation plus scheduling is too slow or fragile.
- Instruction order should first be preserved for audit.

### Authoring pattern

- Pass 1: functional-only register allocation with no reordering.
- Pass 2: schedule the allocated real assembly using split/window heuristic.
- Keep `.alloc.s` and `.opt.s` as distinct generated artifacts.

### Range/correctness requirements

- `.alloc.s` should preserve instruction order while assigning registers.
- `.opt.s` may reorder instructions but must preserve dependencies.

### Validation checklist

- Compare `.sym.S` vs `.alloc.s`: order preserved, concrete registers emitted.
- Compare `.alloc.s` vs `.opt.s`: final schedule changes.
- Treat unused-output warnings as expected only when the driver deliberately
  permits extracted-region dead values.

### Common mistakes

- Running scheduling before allocation on a medium region.
- Mistaking verbose split-heuristic progress for a hang.
- Forgetting to configure live-outs.

## Rule: Workflow C, macro RA then unfold then window-optimize

### When to use

Use for large or repeated kernels where direct allocation on the fully expanded
stream is too expensive.

### Preconditions

- The repeated blocks can be represented as macro-ish pseudo-instructions.
- Macro specs expose all real register constraints.
- Final scheduling will run on unfolded real AArch64 instructions.

### Authoring pattern

- Write macroized symbolic stream.
- Run functional-only synthetic RA.
- Unfold macros without another solver-backed allocation pass.
- Run window optimization on the unfolded real region.
- Keep macro definitions and generated artifacts reproducible.

### Range/correctness requirements

- Macro specs must expose hidden constraints, such as consecutive destination
  registers for structure loads.
- Placeholder macro timing must not be interpreted as final performance.

### Validation checklist

- Compare symbolic macro source to `.alloc.s`.
- Compare `.alloc.s` to `.real_alloc.s` and check macros unfold in the region.
- Compare `.real_alloc.s` to `.opt.s`.
- Inspect hidden constraints such as consecutive register pairs.

### Common mistakes

- Hiding real register constraints inside macro expansion.
- Interpreting synthetic macro timing as real AArch64 timing.
- Removing `@slothy:no-unfold` from scaffolding macros.
