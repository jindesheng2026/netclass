# -*- coding: utf-8 -*-
src = open(r"E:\jin\netclass\tools\audit_all.py", encoding="utf-8").read()
import re
print("行数", len(src.splitlines()))
for m in re.finditer(r'^(def\s+\w+|CHECK\w*|RULES\w*|NAME\w*=)', src, re.M):
    pass
# 打印所有 check 名称
for ln in src.splitlines():
    if '"' in ln and ("check" in ln.lower() or "规则" in ln or "问题" in ln):
        print(ln.strip()[:140])
