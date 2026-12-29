import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, win32com.client as wc
r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2100421")
src=r["path"]; dst=r"E:\jin\netclass\data\tmp_739072.pdf"
if os.path.exists(dst): os.remove(dst)
w=wc.DispatchEx("Word.Application"); w.Visible=False; w.DisplayAlerts=0
doc=w.Documents.Open(src, ReadOnly=True)
doc.SaveAs(dst, FileFormat=17)
doc.Close(False); w.Quit()
import time; [time.sleep(0.3) for _ in range(20)]
import pymupdf as fitz
d=fitz.open(dst); print("页数",len(d),"大小",os.path.getsize(dst))
for i in range(len(d)):
    if "双十一" in d[i].get_text(): print("命中 p%d"%(i+1))
d.close()
