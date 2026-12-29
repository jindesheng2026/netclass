# -*- coding: utf-8 -*-
import sys, os, sqlite3, csv, random
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
res = qa.close_gate(con, ledger=None, apply_=False)
drop = res["drop"]
print("drop", len(drop))
led=os.path.join(ROOT,"data","export","d518_sha_drop.csv")
with open(led,"w",newline="",encoding="utf-8-sig") as fh:
    w=csv.writer(fh); w.writerow([u"题ID",u"卷ID",u"flag",u"sev",u"说明",u"题干"])
    for x in drop:
        w.writerow([x[0],x[1],x[2],x[3],str(x[4])[:60],str(x[5])[:100]])
random.seed(7)
for x in random.sample(drop, min(24,len(drop))):
    qid=x[0]
    r=con.execute("SELECT id,stem,options,answer,analysis,qtype FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*78)
    print("#%d rid=%s [%s] %s" % (qid,x[1],r["qtype"],str(x[4])[:50]))
    print("  干:", (r["stem"] or "").replace("\n"," ")[:90])
    print("  答:", (r["answer"] or "")[:50])
    print("  析:", (r["analysis"] or "")[:60].replace("\n"," "))
con.close()
