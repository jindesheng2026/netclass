# -*- coding: utf-8 -*-
"""从 _under_fix.log 找本轮新题少于旧题、或新题=0 的卷"""
import re
txt = open(r"E:\jin\netclass\data\_under_fix.log", encoding="utf-8").read()
lines = [l for l in txt.splitlines() if " 旧" in l]
pat = re.compile(r"^(\d+) 旧(\d+)/(\d+) 新(\d+)/(\d+) (\S+)")
down, zero = [], []
for l in lines[-1000:]:
    m = pat.match(l.strip())
    if not m:
        continue
    rid, oq, oa, nq, na, st = m.groups()
    rid, oq, oa, nq, na = int(rid), int(oq), int(oa), int(nq), int(na)
    if nq == 0:
        zero.append((rid, oq, oa, st))
    elif nq < oq:
        down.append((rid, oq, oa, nq, na, st))
print("新题=0:", len(zero))
for x in zero:
    print("   ", x)
print("新题<旧题:", len(down))
for x in down:
    print("   ", x)
