# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
sev_cnt=collections.Counter(); patch_cnt=collections.Counter(); buckets=collections.defaultdict(list)
for r in rows:
    q={"id":r["id"],"rid":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"] or "","options":r["options"] or "","answer":r["answer"] or "",
       "analysis":r["analysis"] or "","images":r["images"] or ""}
    for flag,sev,detail in qa.check_q(q):
        if flag!="stem_has_ans": continue
        sev_cnt[str(sev)]+=1
        has_patch=bool(detail and "patch" in str(detail))
        # detail 归类
        if "已从题干截掉" in detail: cat="0_可截patch"
        elif "板块标题" in detail or "栏目名" in detail: cat="0b_栏目名patch"
        elif "多处已填" in detail: cat="2_填空已填"
        elif "连成一体" in detail: cat="2_数字连体"
        elif "抄写" in detail: cat="2_抄写示范"
        elif "只剩" in detail: cat="1_截断过短"
        elif "空壳" in detail: cat="2_答案空壳"
        elif "符号塌陷" in detail or "括号未闭" in detail or "坐标残片" in detail or "比例式碎片" in detail: cat="2_答案塌陷残片"
        else: cat="9_其他:"+detail[:14]
        buckets[cat].append((r["id"],r["resource_id"],r["qtype"],detail))
print("sev 分布:",dict(sev_cnt))
for cat,lst in sorted(buckets.items(),key=lambda kv:-len(kv[1])):
    print("\n%-22s %d"%(cat,len(lst)))
    for x in random.sample(lst,min(4,len(lst))):
        print("    #%d rid=%s [%s] %s"%x)
con.close()
