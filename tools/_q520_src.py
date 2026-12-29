import os, sys, re, sqlite3, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
from docx import Document
q = sqlite3.connect(r"data/app.db").execute("SELECT stem, analysis, answer, resource_id FROM questions WHERE id=1778520").fetchone()
rid = q[3]
print("--- 图文件存在性 ---")
for fn in re.findall(r"【IMG:([^】]+)】", (q[0] or "") + (q[1] or "")):
    p = os.path.join("data", "media", str(rid), fn)
    print(("OK  " if os.path.exists(p) else "MISS"), fn, (A._img_px(rid, fn) if os.path.exists(p) else ""))
print()
print("--- 源 docx 原文（含表格） ---")
d = Document(r"E:\BaiduNetdiskDownload\初中整理266\九年级\九年级下册(1)\九下数学\上海54版\【上海54】九下数学一课一练\28.5 表示一组数据分布的量 同步练习.docx")
print("段落数", len(d.paragraphs), "表格数", len(d.tables))
for i, t in enumerate(d.tables):
    print("[表%d] %dx%d" % (i, len(t.rows), len(t.columns)))
    for row in t.rows:
        print("   " + " | ".join(cell.text.strip().replace("\n", "/") for cell in row.cells))
