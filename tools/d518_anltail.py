# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
# 1) 1930109 flag
for f in con.execute("SELECT flag,sev,active,detail FROM quality_flags WHERE qid=1930109"):
    print("flag:",f["flag"],"sev",f["sev"],"active",f["active"],(f["detail"] or "")[:50])
# 2) 解析尾部重复残留：末段再次出现 (1)要点句，或串下一题题号
rows=con.execute("SELECT id,resource_id,analysis FROM questions WHERE pickable=1").fetchall()
tail_dup=[]; anl_next=[]
for r in rows:
    an=nz(r["analysis"])
    if len(an)<60: continue
    # 尾部 80 字内重复出现小问要点句
    tail=an[-100:]
    if re.search(r'[（(]\s*1\s*[)）]\s*(设|根据|由题意|由|利用|先)',tail) and an.count("（1）")+an.count("(1)")>=3:
        tail_dup.append((r["id"],r["resource_id"],tail[:60].replace("\n"," ")))
    # 串下一题：尾部题号 数字. 解/题
    if re.search(r'\n\s*\d{1,2}[\.、]\s*(解|题|如图|已知|计算)',an[-120:]):
        anl_next.append((r["id"],r["resource_id"],tail[:50].replace("\n"," ")))
print("\n尾部要点重复残留:",len(tail_dup)," 尾部串下一题:",len(anl_next))
for x in tail_dup[:15]: print("  dup #%d rid=%s %s"%x)
for x in anl_next[:15]: print("  nxt #%d rid=%s %s"%x)
con.close()
