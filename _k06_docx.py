# -*- coding: utf-8 -*-
import docx

path = r"D:\资料库\01 教学资源\初中\九年级\数学\00 未分类\广东省深圳市龙岗区2022--2023学年九年级上学期阶段性训练数学试卷（解析版）.docx"
d = docx.Document(path)
print('表格数', len(d.tables))
for ti, t in enumerate(d.tables[:3]):
    print('--- table', ti, len(t.rows), 'x', len(t.columns))
    for row in t.rows:
        print('  |', ' || '.join(c.text for c in row.cells))
