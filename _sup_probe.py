import sys, re; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
for qid in (1106434,1107301,1107319):
    r=db.q1("select q.resource_id rid,q.stem,q.options,r.path,r.name from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    print("\n###",qid,"rid",r["rid"],"|",r["name"][:30])
    print("  stem:",(r["stem"] or "").replace("\n"," ")[:90])
    try: import json; print("  opts:",json.loads(r["options"] or "[]"))
    except Exception as e: print("  opts:",r["options"][:80])
    doc=fitz.open(r["path"])
    found=False
    for pno in range(min(len(doc),30)):
        t=doc[pno].get_text()
        for kw in ("x2+1","x4+x4","x3+x"):
            if kw in t:
                i=t.find(kw); print("  p%d 原卷文本:"%(pno+1), t[max(0,i-40):i+50].replace("\n","⏎"))
                found=True; break
        if found: break
    if not found: print("  原卷文本层未直接命中（可能是上标字符）")
    doc.close()
