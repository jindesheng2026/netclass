import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db, pymupdf as fitz
OUT=r"E:\jin\netclass\data\export"
def shot(qid,page):
    r=db.q1("select r.path from questions q join resources r on r.id=q.resource_id where q.id=?",(qid,))
    doc=fitz.open(r["path"]); doc[page-1].get_pixmap(dpi=150).save(os.path.join(OUT,"q%d_p%d_20261214.png"%(qid,page))); doc.close()
    print("q%d_p%d"%(qid,page))
shot(2149265,2); shot(2123603,3); shot(2150563,2); shot(1865788,8)
