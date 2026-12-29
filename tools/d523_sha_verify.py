# -*- coding: utf-8 -*-
import sqlite3, os, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
# 1202729 误标摘标
con.execute("""UPDATE quality_flags SET active=0, detail='误标:坐标题靠图,题干文字未嵌答案值,图落地在位', source='d523'
WHERE qid=1202729 AND flag='stem_has_ans'""")
con.commit()
# 回读
for q in (388007,1259079,1268676,1700121,1702001,1951828,1202729):
    d=con.execute("SELECT stem,answer FROM questions WHERE id=?",(q,)).fetchone()
    fl=con.execute("SELECT active,flag FROM quality_flags WHERE qid=? AND flag='stem_has_ans'",(q,)).fetchone()
    print("#%d A=%s 标active=%s"%(q,d["answer"],fl["active"] if fl else "无标"))
    print("   ",repr(d["stem"][:70]))
left=con.execute("""SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='stem_has_ans' AND f.active=1 AND q.pickable=1""").fetchone()["c"]
print("剩余在池 stem_has_ans",left)
con.close()
