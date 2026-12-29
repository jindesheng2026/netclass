# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
PAT = re.compile(r"（20[0-9]{2}•|（20[0-9]{2}）")
Z = re.compile(r"\n\s*\d{2,4}．")
KP = re.compile(r"\n?\s*考点[一二三四五六七八九十]、")
YS = re.compile(r"【要点诠释】|要点诠释：")
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("""select id, resource_id, length(analysis), analysis, stem
        from questions where pickable=1 and length(analysis)>260
        and (analysis like '%【要点诠释】%' or analysis like '%考点%' or analysis like '%典例%')
        limit 4000""").fetchall()
print("粗筛:", len(rows))
hit = []
for r in rows:
    t = tuple(r)
    a = t[3] or ""
    marks = []
    m = Z.search(a)
    if m: marks.append(("题号", m.start()))
    m = KP.search(a)
    if m: marks.append(("考点", m.start()))
    m = YS.search(a)
    if m: marks.append(("要点诠释", m.start()))
    if marks:
        hit.append((t[0], t[1], t[2], min(marks, key=lambda x: x[1])))
print("\n命中（analysis 里出现后续题号/考点/要点诠释）:", len(hit))
for h in hit[:15]:
    print("#%-8s rid=%-7s len=%-5s %s@%s" % (h[0], h[1], h[2], h[3][0], h[3][1]))
