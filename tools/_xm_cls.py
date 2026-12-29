# -*- coding: utf-8 -*-
import csv, sqlite3, re, collections, difflib
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\跨题合并_20261205.csv", encoding="utf-8-sig")))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
SUB = re.compile(r"^\s*(?:（\s*\d+\s*）|\(\s*\d+\s*\)|[①②③④⑤⑥])")
SUBQ = re.compile(r"^\s*(?:问题|请问|简答|回答|材料|阅读|根据)")
cls = collections.Counter(); tagged = []
for r in rows:
    a = c.execute("select stem from questions where id=?", (int(r["前题id"]),)).fetchone()[0] or ""
    b = c.execute("select stem from questions where id=?", (int(r["后题id"]),)).fetchone()[0] or ""
    sim = difflib.SequenceMatcher(None, re.sub(r"\s+","",a), re.sub(r"\s+","",b)).quick_ratio()
    if sim > 0.8:
        t = "重复题(模板/同题两版)"
    elif SUB.match(b) or SUBQ.match(b):
        t = "材料题拆开(应合并)"
    elif re.search(r"（\s*）|\(\s*\)|_{2,}", a):
        t = "真吞并(应切分)"
    else:
        t = "待人工判断"
    cls[t] += 1
    tagged.append(r + [t])
print("分类:", dict(cls))
p = r"E:\jin\netclass\data\export\跨题合并_20261205.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["卷id","卷名","前题id","后题id","前seq","后seq","重叠字数","切点","题干长","切点前文","被吞内容","归类"])
    for r in tagged: w.writerow(list(r.values()) + [r[-1]])
print("->", p)
for t in cls:
    ex = [x for x in tagged if x[-1] == t][:2]
    print("\n[%s]" % t)
    for r in ex:
        a = c.execute("select stem from questions where id=?", (int(r["前题id"]),)).fetchone()[0] or ""
        b = c.execute("select stem from questions where id=?", (int(r["后题id"]),)).fetchone()[0] or ""
        print("   卷%s A尾:%r" % (r["卷id"], a[-45:]))
        print("        B头:%r" % b[:45])
