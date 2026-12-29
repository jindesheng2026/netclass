# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
URL=re.compile(r"https?://|www\.|微信|公众号|扫码|关注|抖音|小红书|qq群|QQ群|联系电话|客服")
NOTICE=re.compile(r"^(测试范围|考试范围|难度系数|注意事项|试卷说明|本试卷说|考生|一、选择题|第[一二三四五六七八九十]大题)")
FFFD=re.compile(u"\ufffd")
AD=re.compile(r"必刷|压轴题|考点专练|类题型突破|分层练习|解析版|汇编|易错题|百练|通关")
buck=collections.defaultdict(list)
for r in rows:
    blob="\n".join([r["stem"] or "",r["options"] or "",r["answer"] or "",r["analysis"] or ""])
    if URL.search(blob): buck["网址/社媒"].append(r)
    if FFFD.search(blob): buck["替换符FFFD"].append(r)
    st=(r["stem"] or "").strip()
    if NOTICE.search(st): buck["卷首须知/大题号"].append(r)
print("在池",len(rows))
for k,l in buck.items():
    print(k,len(l))
    for r in l[:6]:
        print("   #%d [%s] %s"%(r["id"],r["qtype"],(r["stem"] or "").replace("\n"," ")[:40]))
con.close()
