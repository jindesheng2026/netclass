import os, sys, re
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import sqlite3, textkit, docx
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rid = int(sys.argv[1])
r = dict(c.execute("select * from resources where id=?", (rid,)).fetchone())
print(r["name"], r["ext"], r["parse_status"], r["question_count"])
dx = textkit.convert_doc(r["path"], r"data/_doc_cache")
d = docx.Document(dx)
ls = [p.text for p in d.paragraphs]
print("段落", len(ls))
for i, x in enumerate(ls[:25]):
    if x.strip():
        print("%3d | %s" % (i, x[:100]))
print("... 答案相关 ...")
for i, x in enumerate(ls):
    if re.search(r"参考答案|答案与解析|【答案】|答案：", x):
        print("%3d | %s" % (i, x[:100]))
        for j in range(i + 1, min(i + 8, len(ls))):
            print("    %3d | %s" % (j, ls[j][:100]))
        break
