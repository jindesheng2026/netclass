import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
from docx import Document
p=db.q1("select path from resources where id=?",(731279,))["path"]
doc=Document(p)
for i,par in enumerate(doc.paragraphs):
    t=par.text
    if "定义运算" in t or "a∗b" in t or "a*b" in t:
        print(i, "|", t[:300])
        for k in range(i+1,min(i+6,len(doc.paragraphs))):
            tt=doc.paragraphs[k].text
            if tt.strip(): print("   +", k, "|", tt[:200])
