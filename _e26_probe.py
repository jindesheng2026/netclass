# -*- coding: utf-8 -*-
import sqlite3, re, json, glob
d = sqlite3.connect(r"E:\jin\netclass\data\app.db")
f = sorted(glob.glob(r"E:\jin\netclass\data\export\故选不符台账_*.json"))[-1]
o = json.load(open(f, encoding="utf-8"))
print(f, "fix", len(o["fix"]), "queue", len(o["queue"]))
EVID = re.compile(r"([A-H])\s*(项|选项)?\s*(正确|错误|不符合|符合题意)")
for q, a, L, s, n in o["fix"][:8]:
    an = d.execute("select analysis from questions where id=?", (q,)).fetchone()[0] or ""
    hits = [(m.group(0), an[max(0, m.start() - 40):m.end() + 15]) for m in EVID.finditer(an)]
    print("----", q, "ans", a, "故选", L, "sup", s, "neg", n)
    for h in hits[:3]:
        print("    ", h[0], "|", repr(h[1]))
