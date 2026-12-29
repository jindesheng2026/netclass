# -*- coding: utf-8 -*-
"""全库扫「名字像答案文件」的卷：名字含 参考答案/答案/解析版 且非 notpaper，列题数分布与前 40 例。"""
import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""SELECT id,name,parse_status,question_count,answer_count
 FROM resources WHERE dup_of IS NULL AND COALESCE(parse_status,'')<>'notpaper'
 AND (name LIKE '%参考答案%' OR name LIKE '%答案.pdf%' OR name LIKE '%答案.docx%'
      OR name LIKE '%答案.doc%' OR name LIKE '%答案卷%' OR name LIKE '%答案(1)%')
 ORDER BY question_count DESC""").fetchall()
print("命中", len(rows))
from collections import Counter
print("题数分布", Counter("0" if r[3] == 0 else "1-5" if r[3] <= 5 else "6-10" if r[3] <= 10
                          else "11-20" if r[3] <= 20 else "20+" for r in rows))
print("状态", Counter(r[2] for r in rows))
for r in rows[:40]:
    print("  %-7s %-9s %3d题 %3d答 %s" % (r[0], r[2], r[3], r[4], (r[1] or "")[:56]))
