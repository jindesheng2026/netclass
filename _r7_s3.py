import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
for qid in (2106839,2125388,2133757,2133920):
    r=db.q1("select resource_id,stem from questions where id=?",(qid,))
    print("#%d rid%d ...%s"%(qid,r["resource_id"],(r["stem"] or "")[-80:].replace("\n"," ⏎ ")))
