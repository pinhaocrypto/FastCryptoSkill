#!/usr/bin/env python3
"""Slothy driver template.

Fill the placeholders from kernel-contract-template.yml. This template is a
starting point only. The user runs Slothy externally.
"""

from pathlib import Path

import slothy
import slothy.targets.aarch64.aarch64_neon as AArch64_Neon
import slothy.targets.aarch64.cortex_a55 as Target_Model


SOURCE = Path("KERNEL.sym.S")
OUTPUT = Path("KERNEL.opt.S")
REGION_START = "KERNEL_slothy_start"
REGION_END = "KERNEL_slothy_end"


def configure(s):
    s.config.variable_size = True
    s.config.constraints.allow_reordering = True
    s.config.constraints.functional_only = False
    s.config.constraints.allow_spills = False

    # Adjust reserved registers to the ABI and kernel contract.
    s.config.reserved_regs = list(s.config.reserved_regs) + [
        "x18",
        "x19", "x20", "x21", "x22", "x23", "x24",
        "x25", "x26", "x27", "x28", "x29", "x30",
    ]


def main():
    s = slothy.Slothy(AArch64_Neon, Target_Model)
    configure(s)
    s.load_source_from_file(str(SOURCE))
    s.optimize(start=REGION_START, end=REGION_END)
    s.write_source_to_file(str(OUTPUT))


if __name__ == "__main__":
    main()
