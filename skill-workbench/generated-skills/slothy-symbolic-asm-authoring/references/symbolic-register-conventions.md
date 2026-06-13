# Symbolic Register Conventions

Use this reference when writing `.S` sources intended for Slothy allocation.

## Rule: Symbolic vector names represent logical values

### When to use

Use for AArch64 Neon temporary values inside a Slothy optimization region.

### Preconditions

- The kernel contract identifies logical values and data dependencies.

### Authoring pattern

```asm
ldr     Q<a0>, [x0]
ldr     Q<a1>, [x0, #16]
add     V<sum0>.8h, V<a0>.8h, V<a1>.8h
str     Q<sum0>, [x1]
```

- Use names such as `a0`, `a1`, `sum0`, `diff0`, `prod0`, `red0`.
- Treat each symbolic name as one logical value.
- Use `Q<name>` and `V<name>.8h` as different views of the same vector value.
- Create new names when a value changes semantically.

### Range/correctness requirements

- Each symbolic value must have the range promised by the kernel contract.
- A reused symbolic name must still denote the same logical value.

### Validation checklist

- Check every symbolic use has a definition.
- Check no live value is overwritten by reusing its name.
- Check lane suffixes match the instruction.
- Run `scripts/check-symbolic-asm.py`.

### Common mistakes

- Defining `Q<t>` twice while the first `t` is still live.
- Using `V<a0>.4s` when the contract expects `V<a0>.8h`.
- Hiding a reduction or range change behind the same symbolic name.

## Rule: Keep pointer and ABI registers concrete by default

### When to use

Use for function inputs, output pointers, stack pointer, frame pointer, link
register, and fixed platform registers.

### Preconditions

- ABI and memory contract are known.

### Authoring pattern

- Use concrete GPRs such as `x0`, `x1`, `x2` for ABI pointers.
- Use concrete `sp`, `x29`, `x30` only according to ABI/prologue policy.
- Reserve platform registers such as `x18` when required.
- Avoid symbolic GPRs unless the active Slothy target model clearly supports
  them.

### Range/correctness requirements

- Memory addressing must match the kernel contract exactly.
- Pointer increments must be public and deterministic.

### Validation checklist

- Check function ABI.
- Check all loads/stores map to contract memory regions.
- Check reserved GPRs are configured in the driver.
- Run `scripts/check-physical-reg-leaks.py`.

### Common mistakes

- Letting Slothy allocate ABI-reserved registers.
- Making address arithmetic symbolic without target-model support.
- Forgetting that `x18` may be platform-reserved.

## Rule: Physical vector registers are leaks unless explicitly reserved

### When to use

Use for symbolic sources before running Slothy.

### Preconditions

- The source is intended to be allocated by Slothy.

### Authoring pattern

- Prefer `Q<name>` or `V<name>.<lanes>` inside regions.
- Use physical `v0` to `v31` only for ABI-fixed, precolored, or explicitly
  reserved cases.

### Range/correctness requirements

- Any physical vector register in a region must be listed in the kernel
  contract and driver reserved/clobber policy.

### Validation checklist

- Scan for `v0` to `v31` inside Slothy regions.
- Explain every intentional physical vector register.
- Run `scripts/check-physical-reg-leaks.py`.

### Common mistakes

- Leaving physical registers from a handwritten prototype.
- Using physical registers in comments that get copied into emitted code.
- Forgetting to reserve a fixed vector register in the driver.
