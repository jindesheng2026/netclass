import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
from docx import Document
import fitz, warnings
warnings.filterwarnings("ignore")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
def show(qid, match_kw, span=26):
    q = c.execute("SELECT resource_id, stem FROM questions WHERE id=?", (qid,)).fetchone()
    r = c.execute("SELECT path, ext FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("=" * 18, "#%s  %s" % (qid, os.path.basename(r["path"])))
    path = r["path"]
    if path.lower().endswith(".docx"):
        paras = [p.text for p in Document(path).paragraphs]
        idx = [i for i, t in enumerate(paras) if match_kw in t]
        for i in idx[:2]:
            for j in range(max(0, i - 1), min(len(paras), i + span)):
                t = paras[j].strip()
                if t:
                    print("%4d| %s" % (j, t[:120]))
            print("   ...")
    elif path.lower().endswith(".pdf"):
        d = fitz.open(path)
        for pno in range(d.page_count):
            t = d[pno].get_text()
            if match_kw in t:
                print("---- p%d ----" % (pno + 1))
                print(t[:1800])
                break
        d.close()

show(725508, "正方体", 16)
show(1207547, "ab＝7", 8)
show(820403, "二力平衡条件", 14)
