import sys; sys.path.insert(0,r"E:\jin\netclass")
import textkit, db
r=db.q1("select path from resources where id=739072")
lines,_=textkit.extract_docx(r["path"])
print("总行",len(lines))
for i,l in enumerate(lines):
    if "单件利润" in l or "第1单" in l or "双十一" in l:
        for j in range(max(0,i-3),min(len(lines),i+9)):
            print(j,"|",lines[j][:120])
        print("-"*50)
