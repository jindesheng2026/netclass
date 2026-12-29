# -*- coding: utf-8 -*-
import re
src = open(r"E:\jin\netclass\parser.py", encoding="utf-8").read().splitlines()
for i, ln in enumerate(src, 1):
    if "_pdf_blocks" in ln or "def _build_question" in ln or "def parse_resource" in ln:
        print(i, ln)
print("---")
print("\n".join("%d %s" % (i, src[i-1]) for i in range(1002, 1060)))
