# -*- coding: utf-8 -*-
# D510 特殊角三角函数解析代入塌陷粗扫（只读 dry）。
# 候选：数学在池，题干/解析含 sin/cos/tan + 30/45/60/90°。
# 先统计候选规模与解析是否含根式/特殊值，再抽样定性塌陷信号。
import sqlite3, re, csv, os, sys

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export"
TRIG = re.compile(r"(tan|sin|cos)\s*2?\s*(30|45|60|90)\s*°")
# 已修的 sin²/cos²/tan² 平方型（§104），另案排除
SQ = re.compile(r"(sin|cos|tan)2\s*(30|45|60|90)\s*°")

con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
rows = con.execute("""
    SELECT q.id, q.resource_id, q.qtype, q.stem, q.options, q.answer, q.analysis,
           q.images, q.has_answer, q.pickable, r.subject
    FROM questions q JOIN resources r ON r.id = q.resource_id
    WHERE r.subject='数学' AND q.pickable=1
""").fetchall()

cand = []
for q in rows:
    blob = "\n".join(x or "" for x in (q["stem"], q["options"], q["analysis"]))
    if not TRIG.search(blob):
        continue
    trig = TRIG.findall(blob)
    an = q["analysis"] or ""
    has_sqrt = ("√" in an) or ("sqrt" in an.lower())
    cand.append(dict(
        id=q["id"], rid=q["resource_id"], qtype=q["qtype"],
        trig="".join(t[0] for t in trig[:3]),
        ans=q["has_answer"],
        an_len=len(an), has_sqrt=int(has_sqrt),
        stem=(q["stem"] or "")[:90], analysis=an[:160],
    ))

print("数学在池含特殊角三角函数候选:", len(cand))
print("解析含√:", sum(c["has_sqrt"] for c in cand), " 解析无√:", sum(1 for c in cand if not c["has_sqrt"]))
print("有答案:", sum(c["ans"] for c in cand))

with open(os.path.join(OUT, "d510_trig_cand.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "rid", "qtype", "trig", "ans", "an_len", "has_sqrt", "stem", "analysis"])
    for c in cand:
        w.writerow([c["id"], c["rid"], c["qtype"], c["trig"], c["ans"], c["an_len"],
                    c["has_sqrt"], c["stem"], c["analysis"]])
con.close()
