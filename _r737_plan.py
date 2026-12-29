import sys, re, json, difflib
sys.path.insert(0, r"E:\jin\netclass")
import db, parser
RID=737469
r=db.q1("select * from resources where id=?",(RID,))
st,qs,msg,q=parser.parse_resource(r)
main=[x for x in qs if (x.get("seq") or 0)<=36]
print("parser",len(qs),"取36",len(main))
rows=db.qall("select id,seq,stem,answer,analysis,pickable from questions where resource_id=? order by id",(RID,))
def N(s): return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]","",s or "")
out=[]
used=[]
for i,qq in enumerate(main,1):
    nb=N(qq.get("stem"))[:60]
    best,bs=None,0
    for row in rows:
        rt=difflib.SequenceMatcher(None,nb,N(row["stem"])[:60]).ratio()
        if rt>bs: bs,best=rt,row
    out.append({"idx":i,"stem":qq.get("stem"),"qtype":qq.get("qtype"),"options":qq.get("options"),"images":qq.get("images"),
                "parser_ans":qq.get("answer"),"old_id":best["id"] if best else None,"old_seq":best["seq"] if best else None,
                "old_ans":best["answer"] if best else "","old_anl":best["analysis"] if best else "","sim":round(bs,2)})
for x in out:
    print("%2d %-6s 相似%.2f 旧id=%-8s 旧ans=%-14s | %s" % (x["idx"],x["qtype"],x["sim"],x["old_id"],(x["old_ans"] or "")[:12], re.sub(r"\s+"," ",x["stem"] or "")[:44]))
json.dump(out, open(r"E:\jin\netclass\data\export\_r737_plan.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
