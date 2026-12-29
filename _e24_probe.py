# -*- coding: utf-8 -*-
import sqlite3, sys
from collections import Counter
sys.path.insert(0, r"E:\jin\netclass")
import _e24_headfoot as H

d = sqlite3.connect(r"E:\jin\netclass\data\app.db")
s = d.execute("select stem from questions where id=132021").fetchone()[0]
new = "\n".join([("<DROP>" if r is None else r) for r, ch in [H.clean_line(x) for x in s.split("\n")]])
print("OLD:", repr(s[:220]))
print("NEW:", repr(new[:220]))

cnt = Counter()
rows = d.execute("select stem from questions where stem like '%http%' or stem like '%www.%' or stem like '%资源网%' or stem like '%教育网%' or stem like '%学科网%' or stem like '%c-n-j-y%' or stem like '%cnjy%'").fetchall()
for (st,) in rows:
    for ln in st.split("\n"):
        t = ln.strip()
        if not (H.URL.search(t) or H.SITE.search(t) or H.DOM.search(t) or H.NOISE.search(t)):
            continue
        for m in list(H.DOM.finditer(t)) + list(H.NOISE.finditer(t)) + list(H.SITE.finditer(t)) + list(H.URL.finditer(t)):
            cnt[m.group(0)] += 1
for k, v in cnt.most_common(30):
    print(v, repr(k))
