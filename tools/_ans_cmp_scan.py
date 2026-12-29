# -*- coding: utf-8 -*-
"""全库：fill/choice 题 answer 与解析「故答案为」比对，找『答案抓成变量/碎片』的同类题"""
import os, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
RE = re.compile(r'故答案为[：:]?\s*([^\n。．；，]{1,40})')
NORM = lambda s: re.sub(r'[\s．。，,；;:：]', '', s or '')

rows = []
for q in c.execute("SELECT q.id, q.resource_id, q.qtype, q.answer, q.analysis, r.subject FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.answer IS NOT NULL AND q.answer<>'' AND q.analysis LIKE '%故答案为%'"):
    m = RE.findall(q["analysis"] or "")
    if not m:
        continue
    a, b = NORM(q["answer"]), NORM(m[-1])
    if not a or not b:
        continue
    if a == b or a in b or b in a:
        continue
    rows.append({"qid": q["id"], "rid": q["resource_id"], "subj": q["subject"], "type": q["qtype"],
                 "ans": q["answer"][:40], "ana": m[-1].strip()[:40]})
print("不一致", len(rows), "题", len({r['qid'] for r in rows}))
print("题型", collections.Counter(r["type"] for r in rows).most_common(6))
print("科目", collections.Counter(r["subj"] for r in rows).most_common(6))
short = [r for r in rows if len(NORM(r["ans"])) <= 2]
print("库答案 ≤2 字", len(short))
print("\n样本 15:")
for r in rows[:15]:
    print("  q%d %s %s | 库:%-14s 解析:%s" % (r["qid"], r["subj"], r["type"][:4], r["ans"][:14], r["ana"][:20]))
json.dump(rows, open(r"data\_ans_cmp_scan.json", "w", encoding="utf-8"), ensure_ascii=False)
