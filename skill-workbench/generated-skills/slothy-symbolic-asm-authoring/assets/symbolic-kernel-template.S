// Slothy symbolic AArch64 Neon kernel template.
// Fill this from assets/kernel-contract-template.yml.
// Keep this source clean and dataflow-oriented. Do not hand-schedule final code.

.text
.align 4
.global KERNEL_NAME
.type KERNEL_NAME, %function

KERNEL_NAME:
    // ABI inputs:
    // x0 = input/output pointer placeholder
    // x1 = input pointer placeholder
    // x2 = constants pointer placeholder
    //
    // Keep prologue, epilogue, and ABI scaffolding outside Slothy region unless
    // the contract explicitly includes them.

KERNEL_NAME_slothy_start:
    // range: document input ranges here
    // const: document constant representation here
    // memory: document load/store contract here

    ldr     Q<a0>, [x0]
    ldr     Q<a1>, [x1]
    add     V<sum0>.8h, V<a0>.8h, V<a1>.8h
    str     Q<sum0>, [x0]

KERNEL_NAME_slothy_end:
    ret

.size KERNEL_NAME, .-KERNEL_NAME
