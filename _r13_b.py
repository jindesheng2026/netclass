import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
Q={2149265:"学子餐厅",2123603:"求下列各式中的",2150563:"非负整数解",1865788:"一元一次不等式"}
for qid,kw in Q.items():
    r=db.q1("select q.resource_id,q.seq,r.path,r.name from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    p=r["path"]; print("="*60,"\n",qid,"seq",r["seq"],r["name"][:40]); print("  文件存在:",os.path.exists(p or ""))
    if not os.path.exists(p or ""): continue
    doc=fitz.open(p)
    hits=[i+1 for i in range(len(doc)) if kw in doc[i].get_text()]
    print("  页数",len(doc),"命中",hits[:8])
    doc.close()
