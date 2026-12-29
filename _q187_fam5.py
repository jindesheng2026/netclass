# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0, r"E:\jin\netclass")
import db
KP = re.compile(r"\n\s*考点\s*[一二三四五六七八九十0-9]{1,2}\s*[、：:]")
Z4 = re.compile(r"\n\s*\d{1,4}．\s*(（(?:19|20)\d{2}|（2\d-|\d{2}\s*[-\u2011]\s*\d{2}\s*[学])")
ZF = re.compile(r"\n\s*\d{1,4}．\s*【")
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("select id, resource_id, analysis from questions where pickable=1 and length(analysis)>=120").fetchall()
    hit = []
    for r in rows:
        t = tuple(r)
        a = t[2] or ""
        cands = [m for m in (KP.search(a), Z4.search(a), ZF.search(a)) if m]
        if not cands: continue
        best = min(cands, key=lambda m: m.start())
        if best.start() > 20:
            hit.append([t[0], t[1], len(a), best.start(), best.group(0)[:24].replace("\n", "/")])
    print("严格命中:", len(hit))
    json.dump(hit, open(r"E:\jin\netclass\data\export\_q187_fam_hit3.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for h in hit[:25]:
        print("#%-8s rid=%-7s len=%-5s pos=%-5s %r" % tuple(h))
