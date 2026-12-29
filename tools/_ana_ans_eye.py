# -*- coding: utf-8 -*-
"""抽答案候选人工抽检：随机 18 条，打印题干/抽到答案/解析尾部"""
import os, sys, json, random, sqlite3
os.chdir(r"E:\jin\netclass")
cand = json.load(open(r"data\_ana_ans_cand.json", encoding="utf-8")) if os.path.exists(r"data\_ana_ans_cand.json") else []
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.stem, q.analysis, r.subject FROM questions q JOIN resources r ON r.id=q.resource_id
                       WHERE q.has_answer=0 AND q.analysis LIKE '%故答案为%'""").fetchall()
random.seed(7)
pick = random.sample(rows, min(18, len(rows)))
for r in pick:
    a = r["analysis"] or ""
    i = a.rfind("故答案为")
    print("题%-8s %-4s 题干:%s" % (r["id"], r["subject"], (r["stem"] or "")[:56].replace("\n", " ")))
    print("    解析尾部: %s" % a[i:i + 70].replace("\n", " "))
