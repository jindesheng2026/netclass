# -*- coding: utf-8 -*-
"""按关键词在源 PDF 里定位题干原文（只读，打印上下文）"""
import os, re, sys, sqlite3
import fitz
os.chdir(r"E:\jin\netclass")

JOBS = {
    732698: ["求a+b", "二元一次方程", "解是"],
    732838: ["x(x", "x（x", "+10", "整式"],
    732844: ["抄错符号", "得到的答案是", "3x"],
    733088: ["抄错符号", "得到的答案是", "3x"],
    734410: ["合适的a", "代入求解", "选一个"],
    736796: ["的解是", "一元二次方程"],
    736795: ["落在", "cos", "一直线上"],
}

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for rid, kws in JOBS.items():
    r = c.execute("SELECT id, name, path FROM resources WHERE id=?", (rid,)).fetchone()
    print("=" * 90)
    print("卷%s %s" % (rid, r["name"][:56]))
    doc = fitz.open(r["path"])
    for kw in kws:
        for pno in range(len(doc)):
            t = doc[pno].get_text()
            i = t.find(kw)
            if i < 0:
                continue
            seg = re.sub(r"\s+", " ", t[max(0, i - 160): i + 300])
            print("  [p%d] kw=%s -> %s" % (pno + 1, kw, seg[:440]))
            break
    doc.close()
