# -*- coding: utf-8 -*-
from docx import Document
p=r"D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期中\广东省深圳市龙华区新华中学2021-2022学年七年级上学期期中数学试题（解析版）.docx"
doc=Document(p)
for i,par in enumerate(doc.paragraphs):
    t=par.text.strip()
    if t and ("10%" in t or "降价" in t or "号码" in t or "售价" in t or "8." in t[:4] or "8．" in t[:4]):
        print(f"[{i}] {t[:120]}")
