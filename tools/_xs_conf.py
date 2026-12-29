# -*- coding: utf-8 -*-
"""输出人工核对后的确认清单"""
import sys, os, sqlite3, csv
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"; OUT = r"E:\jin\netclass\data\export"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
CONF = [
 (16724,"数学","物理","内容全是电学：滑动变阻器/伏安法测小灯泡电功率/电压表","卷名写数学，题目是物理"),
 (11671,"数学","物理","同上（与 16724 同名，重复入库）",""),
 (11722,"数学","物理","同上（与 16724 同名，重复入库）",""),
 (29389,"生物","物理","战场/压强/摩擦力/液体压强实验","卷名写生物，题目是物理"),
 (1732,"物理","化学","溶液/化学方程式/化学式/溶质质量分数","卷名写化学，题目是化学"),
 (1734,"物理","化学","同上（同批 A4 答题卡）",""),
 (45598,"数学","英语","英语听力对话原文（W:/M:）","卷名写英语答案，题目是英语"),
 (45685,"语文","数学","数学竞赛题（汉字算式/平均数/整数分组）","卷名写数学参考解答，题目是数学"),
]
rows = []
for rid, old, new, why, note in CONF:
    r = c.execute("SELECT id,name,subject,grade,stage,question_count,path,dup_of FROM resources WHERE id=?", (rid,)).fetchone()
    rows.append([r["id"], r["name"], r["subject"], new, r["question_count"], r["grade"] or "", why, note or "", "dup_of=%s" % (r["dup_of"] or ""), r["path"]])
with open(os.path.join(OUT,"跨科错配_确认清单_20261206.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["资源id","卷名","现学科","建议改","题数","年级","判定依据","备注","重复标记","路径"])
    for x in rows: w.writerow(x)
print("确认错标", len(rows), "条，合计", sum(x[4] or 0 for x in rows), "题")
for x in rows:
    print(f"  [{x[0]}] {x[2]}→{x[3]} 题{x[4]} | {x[1][:46]} | {x[8]}")
# 另两类
for rid in (20058, 730518):
    r = c.execute("SELECT id,name,subject,question_count FROM resources WHERE id=?", (rid,)).fetchone()
    print(f"  (另列) [{r['id']}] 标{r['subject']} 题{r['question_count']} | {r['name'][:44]}")
