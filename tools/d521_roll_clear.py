# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, time
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
ids=[int(r["qid"]) for r in csv.DictReader(open(os.path.join(EXP,"d521_roll_good.csv"),encoding="utf-8-sig"))]
TAG=re.compile(u"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(u"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|分层练习|真题|通关|百练|专项训练|必刷|百题")
PAGE=re.compile(u"页\s*第?\s*[0-9一二三四五六七八九十]*")
cleared=0
for i in ids:
    r=con.execute("SELECT answer FROM questions WHERE id=?",(i,)).fetchone()
    a=r["answer"] or ""
    # 已剥净：无 TAG、无卷名页脚 → 清旧 relic_roll 标
    if not TAG.search(a) and not (PAGE.search(a) and PAPER.search(a)):
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='answer_relic_roll'",(i,))
        cleared+=1
con.commit()
print("清过期 relic_roll 标",cleared,"/",len(ids))
n=con.execute("SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='answer_relic_roll' AND q.pickable=1").fetchone()["c"]
print("relic_roll 在池余量",n)
con.close()
