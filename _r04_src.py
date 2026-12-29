# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
from docx import Document
p = r"D:\资料库\01 教学资源\初中\九年级\数学\统考真题\月考\广东省深圳市福田区彩田学校2022--2023学年九年级上学期9月月考数学卷（解析版）.docx"
doc = Document(p)
print("tables:", len(doc.tables))
for ti, t in enumerate(doc.tables):
    rows = len(t.rows); cols = len(t.columns)
    txt = [[c.text.strip() for c in r.cells] for r in t.rows]
    # 只打印含 普通款/升级款/产品种类 的表
    flat = " ".join(" ".join(r) for r in txt)
    if "普通款" in flat or "升级款" in flat or "产品种类" in flat:
        print("="*10, "table", ti, rows, "x", cols)
        for r in txt:
            print(r)
