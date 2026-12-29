# -*- coding: utf-8 -*-
"""2922 卷里名字「像纯答案文件」的收紧子集：含答案且不含 试卷/试题/练习/训练/测试/卷/真题"""
import sqlite3, re, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""SELECT id,name,parse_status,question_count,answer_count
 FROM resources WHERE dup_of IS NULL AND COALESCE(parse_status,'')<>'notpaper'
 AND (name LIKE '%参考答案%' OR name LIKE '%答案.pdf%' OR name LIKE '%答案.docx%'
      OR name LIKE '%答案.doc%' OR name LIKE '%答案卷%' OR name LIKE '%答案(1)%')
 ORDER BY question_count DESC""").fetchall()
BAD = ("试卷", "试题", "练习", "训练", "测试", "卷", "真题", "作业", "习题", "单元", "讲义", "题集", "专题")
sub = [r for r in rows if not any(b in (r[1] or "") for b in BAD)]
print("收紧后", len(sub))
json.dump([r[0] for r in sub], open(r"E:\jin\netclass\data\export\答案名_纯答案候选.json", "w"), ensure_ascii=False)
for r in sub[:50]:
    print("  %-7s %-9s %3d题 %3d答 %s" % (r[0], r[2], r[3], r[4], (r[1] or "")[:56]))
