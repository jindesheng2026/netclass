# -*- coding: utf-8 -*-
"""题目配图补 max-width:100%：横长图（如化学四联示意图）不再被容器裁掉右边。"""
p = r"E:\jin\netclass\app.py"
s = open(p, encoding="utf-8").read()
pairs = [
    ('style="max-height:min(16em,220px);width:auto"',
     'style="max-height:min(16em,220px);max-width:100%;width:auto"'),
    ('style="max-height:min(9em,240px);width:auto"',
     'style="max-height:min(9em,240px);max-width:100%;width:auto"'),
    ('style="max-height:%dpx;width:auto"',
     'style="max-height:%dpx;max-width:100%;width:auto"'),
    ('style="max-height:%dpx"',
     'style="max-height:%dpx;max-width:100%"'),
]
for a, b in pairs:
    n = s.count(a)
    s = s.replace(a, b)
    print("%-55s x%d" % (a[:55], n))
open(p, "w", encoding="utf-8").write(s)
print("done")
