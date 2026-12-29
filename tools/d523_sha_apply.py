# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
JOBS={
 388007:("它的实际长度大约是 15 km","它的实际长度大约是 ____ km"),
 1259079:("旗杆的高度为 12 m","旗杆的高度为 ____ m"),
 1268676:("则 k 的值是 18 ．","则 k 的值是 ____ ．"),
 1700121:("那么该同学的综合成绩是 88 分","那么该同学的综合成绩是 ____ 分"),
 1702001:("那么该同学的综合成绩是 88 分","那么该同学的综合成绩是 ____ 分"),
 1951828:("则△PDE 的周长是 13 cm","则△PDE 的周长是 ____ cm"),
}
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for q,(old,new) in JOBS.items():
    d=con.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    n=(d["stem"] or "").count(old)
    print("#%d old命中=%d A=%s"%(q,n,repr(d["answer"])))
    if n!=1: print("  !! 命中异常，跳过"); continue
    newstem=d["stem"].replace(old,new)
    if ap=="--apply":
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
            (q,d["resource_id"],d["stem"],d["answer"],d["analysis"],"stem_has_ans_fix",tn))
        con.execute("UPDATE questions SET stem=? WHERE id=?",(newstem,q))
        con.execute("""UPDATE quality_flags SET active=0, detail='题干嵌答案值已回填填空线,答案字段保留', source='d523'
        WHERE qid=? AND flag='stem_has_ans'""",(q,))
    print("  ->",repr(newstem[:64]))
if ap=="--apply":
    con.commit(); print("已提交")
con.close()
