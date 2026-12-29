import os, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT q.*, r.name, r.path FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=1918958").fetchone()
print(q["name"], "| seq", q["seq"], "| ans", repr(q["answer"]))
print("STEM:", q["stem"])
doc = fitz.open(q["path"])
print("页数", doc.page_count)
for i in range(min(14, doc.page_count)):
    t = doc[i].get_text()
    if "蓄电池" in t or "电阻为6Ω" in t.replace(" ", ""):
        print("命中页", i + 1)
