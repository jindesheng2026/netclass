# -*- coding: utf-8 -*-
"""D517 硬子集：choice/judge 题答案形态不符（答案不是选项/对错，却带分段小问/解析式/坐标）。
dry 全库在池，导出 CSV 供抽样复核干净率。"""
import sqlite3, os, re, csv, sys

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row

CHOICE_ANS = re.compile(r"^\s*[A-DＡ-Ｄ]?\s*[．.、]?\s*[A-DＡ-Ｄ]?(?:\s*[，,、]\s*[A-DＡ-Ｄ])*")
JUDGE_ANS = re.compile(r"^(对|错|√|×|✓|✗|正确|错误|T|F|T|F|是|否|True|False)")
# 错位答案特征：分段小问编号 / ①②③ / 函数解析式 / 坐标括号 / 分式根式堆叠
SEG = re.compile(r"[（(]\s*[1-9]\s*[)）]|①|②|③|④|y\s*=|𝑦\s*=|=𝑥|=x|𝑥²|x²|x2|𝑡2|坐标|点\(|直线|抛物线")

rows = con.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,pickable,options FROM questions WHERE pickable=1")
hit = []
for r in rows:
    if r["qtype"] not in ("choice", "judge"):
        continue
    ans = (r["answer"] or "").strip()
    if not ans:
        continue
    if r["qtype"] == "judge":
        ok = bool(JUDGE_ANS.match(ans))
    else:
        ok = bool(CHOICE_ANS.match(ans)) and len(re.sub(r"[A-DＡ-Ｄ，,、．.\s]", "", ans)) == 0
    if not ok and SEG.search(ans):
        hit.append(r)

print("choice/judge 答案形态不符（在池）:", len(hit))
os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
with open(r"E:\jin\netclass\data\export\d517_shape_mismatch.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["id", "rid", "seq", "qtype", "answer", "stem_head", "ana_head"])
    for r in hit:
        w.writerow([r["id"], r["resource_id"], r["seq"], r["qtype"],
                    (r["answer"] or "")[:60], (r["stem"] or "").replace("\n", " ")[:50],
                    (r["analysis"] or "").replace("\n", " ")[:50]])

# 随机抽样 24 条打印复核
import random
random.seed(7)
samp = random.sample(hit, min(24, len(hit)))
for r in samp:
    print("-" * 80)
    print("#%d rid=%s seq=%s %s" % (r["id"], r["resource_id"], r["seq"], r["qtype"]))
    print("  ans:", repr((r["answer"] or "")[:70]))
    print("  stem:", repr((r["stem"] or "").replace("\n", " ")[:70]))
    print("  ana :", repr((r["analysis"] or "").replace("\n", " ")[:70]))
con.close()
