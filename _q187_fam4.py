# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0, r"E:\jin\netclass")
import db
KP = re.compile(r"\n\s*考点\s*[一二三四五六七八九十0-9]{1,2}\s*[、：:]")
Z3 = re.compile(r"\n\s*\d{2,4}．\s*(（\d{4}|【|（2\d-|\d{4}|如图|下列|A[．.]|在[如△]|若)")
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("select id, resource_id, analysis from questions where pickable=1 and length(analysis)>=120").fetchall()
    print("池内:", len(rows), flush=True)
    hit = []
    for r in rows:
        t = tuple(r)
        a = t[2] or ""
        m1 = KP.search(a); m2 = Z3.search(a)
        best = None
        if m1: best = m1
        if m2 and (best is None or m2.start() < best.start()): best = m2
        if best and best.start() > 20:
            hit.append([t[0], t[1], len(a), best.start(), best.group(0)[:20].replace("\n", "⏎")])
    print("收紧后命中:", len(hit), flush=True)
    json.dump(hit, open(r"E:\jin\netclass\data\export\_q187_fam_hit2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for h in hit[:30]:
        print("#%-8s rid=%-7s len=%-5s pos=%-5s %r" % tuple(h))
