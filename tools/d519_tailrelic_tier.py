# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT f.qid,f.detail,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.options
 FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid
 WHERE f.flag='tail_relic_clean' AND f.active=1 AND q.pickable=1""").fetchall()
def flat(s): return re.sub(r'\s|_｜|─|—|·|○|★','',s or "")
relic_kw=re.compile(r'学校|班级|学号|姓名|考号|考场|座位号|密封|装订线|答题卡|涂黑|涂改|满分|分钟|听一遍|对话理解|选考题|作图、实验|综合应用|模拟考试|月考试|测试姓名|橡皮擦')
bad=[]; clean=[]
for r in rows:
    st=r["stem"] or ""; f=flat(st)
    tail=st[-50:]
    hit=relic_kw.search(tail)
    # 题干主体过短或纯空位
    if len(f)<12 or (not re.search(r'[一-龥]',f)) or hit:
        bad.append((r["qid"],r["resource_id"],r["qtype"],len(f),bool(hit),(r["answer"] or "")[:14],st[:50].replace("\n"," ")))
    else:
        clean.append(r["qid"])
print("题干主体残缺/残文残留:",len(bad)," 已净:",len(clean))
for x in bad: print("  #%d rid=%s [%s] 字=%d 残词=%s 答:%s 干:%s"%x)
con.close()
