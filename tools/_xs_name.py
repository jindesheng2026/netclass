# -*- coding: utf-8 -*-
"""卷名里写了学科、但与 subject 字段矛盾 —— 这类是铁证，不用看内容"""
import sys, sqlite3, re, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
NAMES = {"物理":"物理","化学":"化学","生物":"生物","数学":"数学","语文":"语文","英语":"英语",
         "历史":"历史","地理":"地理","政治":"道法","道法":"道法","道德与法治":"道法","科学":"科学"}
PAT = re.compile("|".join(sorted(NAMES, key=len, reverse=True)))
bad = []
for r in c.execute("SELECT id,name,subject,path,question_count,grade FROM resources WHERE question_count>0"):
    nm = (r["name"] or "")
    hits = set(NAMES[m.group(0)] for m in PAT.finditer(nm))
    if not hits: continue
    if r["subject"] in hits: continue
    # 排除合卷名（一个名字里出现两个学科，多半是"物理化学"合卷）
    if len(hits) >= 2: continue
    bad.append((r["id"], r["subject"], "/".join(hits), r["question_count"], nm, (r["path"] or "")))
print("卷名与学科矛盾:", len(bad), "份")
cnt = collections.Counter((x[1], x[2]) for x in bad)
for k, v in cnt.most_common(): print("  标", k[0], "名", k[1], ":", v, "份")
print()
for x in sorted(bad, key=lambda y: -y[3])[:40]:
    print(f"{x[0]:>6} 标{x[1]} 名含{x[2]} 题{x[3]} | {x[4][:56]}")
