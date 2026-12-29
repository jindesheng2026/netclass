import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
OUT=r"E:\jin\netclass\data\export"
# 2089310
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2089310")
doc=fitz.open(r["path"])
for i in range(len(doc)):
    if "达州" in doc[i].get_text(): print("2089310 命中 p%d"%(i+1))
doc.close()
# 1869726 直接渲染对应页（seq7 -> 学生版第1页附近）
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=1869726")
doc=fitz.open(r["path"]); print("1869726 页数",len(doc))
for i in range(min(3,len(doc))):
    t=doc[i].get_text(); print("p%d:"%(i+1),t[:200].replace("\n","⏎"))
doc.close()
