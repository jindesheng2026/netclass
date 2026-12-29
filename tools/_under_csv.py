# -*- coding: utf-8 -*-
"""导出本轮三份明细：重解前后对照、标非试卷名单、卷内合并名单"""
import os, json, csv, sqlite3
ROOT = r"E:\jin\netclass"
os.chdir(ROOT)
c = sqlite3.connect(r"data/app.db")
EXP = r"data\export"

# 1) 重解前后
bak = json.load(open(r"data\backup\欠切重解_旧题_20261207_183803.json", encoding="utf-8"))
rows = []
for b in bak:
    rid = b["rid"]
    old = b["old_questions"]
    r = c.execute("SELECT name,question_count,answer_count,parse_status FROM resources WHERE id=?", (rid,)).fetchone()
    if not r:
        continue
    rows.append([rid, (r[0] or "").replace("\n", " ")[:80], len(old),
                 sum(1 for q in old if q.get("has_answer")), r[1], r[2], r[3],
                 r[1] - len(old), r[2] - sum(1 for q in old if q.get("has_answer"))])
rows.sort(key=lambda x: -x[7])
with open(os.path.join(EXP, "欠切重解_前后对照.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rid", "卷名", "重解前题数", "重解前答案", "现在题数", "现在答案", "状态", "题数变化", "答案变化"])
    w.writerows(rows)
print("重解对照", len(rows), "行；净增题", sum(x[7] for x in rows), "净增答案", sum(x[8] for x in rows))

# 2) 标非试卷
mk = json.load(open(r"data\backup\欠切答案文件判非试卷_20261207_183745.json", encoding="utf-8"))
EXCL = {2286, 17634, 17744}
with open(os.path.join(EXP, "欠切_答案文件判非试卷_名单.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rid", "卷名", "原题数", "原答案数"])
    n = 0
    for b in mk:
        if b["rid"] in EXCL:
            continue
        qs = b["questions"]
        w.writerow([b["rid"], (b.get("name") or "").replace("\n", " ")[:90], len(qs),
                    sum(1 for q in qs if q.get("has_answer"))])
        n += 1
print("标非试卷名单", n, "行")

# 3) 卷内合并
dd = json.load(open(r"data\backup\卷内同题合并_20261207_184820.json", encoding="utf-8"))
with open(os.path.join(EXP, "卷内同题合并_明细.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rid", "卷名", "合并前", "合并后", "删除条数", "补答案条数"])
    for b in dd:
        nm = c.execute("SELECT name FROM resources WHERE id=?", (b["rid"],)).fetchone()
        w.writerow([b["rid"], ((nm[0] if nm else "") or "").replace("\n", " ")[:80], b["before"], b["after"],
                    len(b["dropped"]), sum(1 for m in b["merges"] if m["ans"])])
print("卷内合并", len(dd), "卷")
