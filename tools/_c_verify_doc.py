import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
import win32com.client
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT resource_id, stem FROM questions WHERE id=1358891").fetchone()
r = c.execute("SELECT path FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
path = r["path"]
print("文件:", path, os.path.exists(path))
w = win32com.client.Dispatch("Word.Application")
w.Visible = False
doc = w.Documents.Open(path, ReadOnly=True)
txt = doc.Content.Text
doc.Close(False)
w.Quit()
txt = txt.replace("\r", "\n")
lines = [l.strip() for l in txt.split("\n")]
idx = [i for i, l in enumerate(lines) if "熟透了的苹果" in l]
print("命中行:", idx)
for i in idx[:2]:
    for j in range(max(0, i - 2), min(len(lines), i + 20)):
        if lines[j]:
            print("%4d| %s" % (j, lines[j][:110]))
    print("  ...")
