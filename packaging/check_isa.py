#!/usr/bin/env python3
"""Verify an x86-64 binary contains only baseline x86-64 instructions (no AVX/AVX2/FMA/BMI2)."""

from __future__ import annotations

import re
import subprocess
import sys

NON_BASELINE_RE = re.compile(
    r"\t(?:"
    r"(?:vmov|vpadd|vpsub|vpxor|vpor|vpand|vpcmpeq|vpcmpgt|vpmov|vpshuf|vperm|"
    r"vbroadcast|vinsert|vextract|vzeroupper|vfmadd|vfmsub|vfnmadd|vfnmsub|"
    r"vadd|vsub|vmul|vdiv|vsqrt|vmax|vmin|vcmp|vcvt|vxor|vand|vor)[a-z0-9]*|"
    r"(?:mulx|shlx|shrx|sarx|rorx|andn|bextr|blsi|blsmsk|blsr|pdep|pext|bzhi|lzcnt)[lq]?"
    r")\b"
)


def main() -> int:
    if len(sys.argv) != 3:
        print(f"usage: {sys.argv[0]} <objdump-bin> <binary-path>", file=sys.stderr)
        return 2
    objdump_bin, binary_path = sys.argv[1], sys.argv[2]
    out = subprocess.check_output([objdump_bin, "-d", binary_path], text=True, errors="ignore")
    bad = [line for line in out.splitlines() if NON_BASELINE_RE.search(line)]
    if bad:
        print(
            f"ERROR: {binary_path} contains {len(bad)} non-baseline x86-64 instructions:",
            file=sys.stderr,
        )
        for line in bad[:10]:
            print(f"  {line}", file=sys.stderr)
        return 1
    print(f"ISA check OK: {binary_path} uses baseline x86-64 only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
