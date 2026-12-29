# -*- coding: utf-8 -*-
"""扫：题干以版本括号开头，但 60 字内没有闭合的「）」
（= 括号里的年级·来源·考试 描述被整段吃掉，题干只剩开头碎片）
"""
import os, re, sqlite3, collections, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
hit = []
for q in c.execute("SELECT q.id, q.resource_id, q.stem, r.subject FROM resources r JOIN questions q ON q.resource_id=r.id"):
    s = (q["stem"] or "").lstrip()
    if not s.startswith("（"):
        continue
    if not re.match(r"（\s*(\d{2}-\d{2}|20\d\d)", s):
        continue
    if s.find("）", 0, 60) >= 0:
        continue
    hit.append({"qid": q["id"], "rid": q["resource_id"], "subj": q["subject"], "stem": s[:90], "len": len(s)})
print("版本括号 60 字内未闭合（整段丢行嫌疑）:", len(hit), "题 |", len({h["rid"] for h in hit}), "卷")
print(collections.Counter(h["subj"] for h in hit).most_common(6))
for h in hit[:15]:
    line = h["stem"][:70].replace("\n", " / ")
    print("  q" + str(h["qid"]) + " 卷" + str(h["rid"]) + " 长" + str(h["len"]) + " " + str(h["subj"]) + " | " + line)
json.dump(hit, open(r"data\_stem_headcut2.json", "w", encoding="utf-8"), ensure_ascii=False)
