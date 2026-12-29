# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0, r"E:\jin\netclass")
import db
KP = re.compile(r"\n\s*考点\s*[一二三四五六七八九十0-9]{1,2}\s*[、：:]")
Z4 = re.compile(r"\n\s*\d{1,4}．\s*(（(?:19|20)\d{2}|（2\d-[2-3]\d)")
hit = json.load(open(r"E:\jin\netclass\data\export\_q187_fam_hit4.json", encoding="utf-8"))
buckets = {"<40": 0, "40-80": 0, "80-120": 0, ">=120": 0}
small = []
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for h in hit:
        qid, pos = h[0], h[3]
        r = c.execute("select analysis from questions where id=?", (qid,)).fetchone()
        a = (r[0] or "")[:pos].rstrip()
        n = len(a)
        if n < 40: buckets["<40"] += 1; small.append((qid, n, a[-30:]))
        elif n < 80: buckets["40-80"] += 1
        elif n < 120: buckets["80-120"] += 1
        else: buckets[">=120"] += 1
print(buckets)
print("\n截后<40 的 %d 条:" % len(small))
for x in small[:15]:
    print("#%-8s n=%-4s tail=%r" % x)
