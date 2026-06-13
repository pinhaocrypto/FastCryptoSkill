# New Ring Intake Template

Use this template before choosing an implementation strategy.

## Target

- Ring name or local identifier:
- Coefficient ring:
- Polynomial modulus `g(x)`:
- Degree:
- Output convention:
- Exact or rounded operation:

## Operation shape

- Operation type:
- Standalone product, module/matrix-vector product, recursive workload, or leaf:
- Operand reuse:
- Precomputed/transformed operands allowed:
- In-place operation allowed:

## Coefficient ranges

- Input A range:
- Input B range:
- Secret-dependent operands:
- Public operands/constants:
- Expected output range:
- Canonicalization requirement:

## Candidate implementation families

- Direct schoolbook:
- Karatsuba/Toom-Cook:
- Native NTT:
- Incomplete NTT:
- Mixed-radix transform:
- Coefficient switching:
- Auxiliary polynomial embedding:
- Toeplitz/TMVP:
- Short leaf kernels:

## Platform

- Target CPU/ISA:
- Word size and lane model:
- Register pressure concerns:
- Stack/RAM/flash constraints:
- Table storage constraints:
- Constant-time constraints:

## Required decisions before coding

- Chosen algorithm:
- Algebraic preconditions:
- Modular arithmetic strategy:
- Range proof location:
- Reference implementation:
- Benchmark operation:

## Do-not-generalize notes

- Named schemes used only as examples:
- Scheme-specific constants intentionally not reused:
- Assumptions that must be revalidated for this ring:
