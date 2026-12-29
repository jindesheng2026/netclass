# -*- coding: utf-8 -*-
"""B 类精确：答案被截成整数，解析原文答案为分数（数字用空格/换行拆开）"""
import os, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

PATS = [
    re.compile(r"故答案为[：:]\s*(\d+)\s+(\d+)"),
    re.compile(r"故答案为[：:]\s*\n\s*(\d+)\s*\n\s*(\d+)"),
    re.compile(r"故答案为[：:]?\s*(\d+)\s*/\s*(\d+)"),
]
hits = []
for r in c.execute("""SELECT id, resource_id, answer, analysis, pickable FROM questions
   WHERE qtype IN ('fill','solve') AND LENGTH(TRIM(COALESCE(answer,'')))<=2
     AND TRIM(COALESCE(answer,'')) GLOB '[0-9]*' AND analysis LIKE '%故答案为%'"""):
    t = r["analysis"] or ""
    m = None
    for p in PATS:
        m = p.search(t)
        if m:
            break
    if not m:
        continue
    a, b = m.group(1), m.group(2)
    if a == b:
        continue
    if r["answer"].strip() not in (a, b):
        continue          # 答案既不是分子也不是分母 → 不是"截断"型
    hits.append({"qid": r["id"], "rid": r["resource_id"], "ans": r["answer"],
                 "frac": "%s/%s" % (a, b), "pick": r["pickable"]})
print("B 答案被截成整数（解析里答案是 a/b，库里只剩其中一个）：%d 题 / %d 卷（在池 %d）"
      % (len(hits), len({h['rid'] for h in hits}), sum(1 for h in hits if h["pick"] == 1)))
json.dump(hits, open(r"data\_u3_B.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for h in hits[:12]:
    print("   #%s 卷%s ans=%r 应为 %s 在池=%s" % (h["qid"], h["rid"], h["ans"], h["frac"], h["pick"]))
