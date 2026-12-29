import sys, json, os, re; sys.path.insert(0,r"E:\jin\netclass")
import db
from PIL import Image
for qid in (2101929,1651296):
    r=db.q1("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,r.name,r.path from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    print("="*72)
    print("id",r["id"],"rid",r["resource_id"],"seq",r["seq"],r["qtype"])
    print("卷",r["name"][:44],"|",r["path"][:80])
    print("stem:",(r["stem"] or "").replace("\n"," ⏎ ")[:400])
    print("opts:",json.loads(r["options"] or "[]"))
    print("ans:",(r["answer"] or "")[:80])
    print("ana:",(r["analysis"] or "").replace("\n"," ⏎ ")[:300])
    for fld,txt in (("stem",r["stem"]),("options",r["options"]),("analysis",r["analysis"])):
        for m in re.finditer(r"【IMG:([^】]+)】", txt or ""):
            fp=os.path.join(r"E:\jin\netclass\data\media",str(r["resource_id"]),m.group(1))
            if os.path.exists(fp):
                im=Image.open(fp); px=list(im.convert("L").getdata()); nz=sum(1 for v in px if v<235)
                print("   %s %s %s 非白%.2f%%"%(fld,m.group(1),im.size,100*nz/len(px)))
            else: print("   %s %s 缺失"%(fld,m.group(1)))
