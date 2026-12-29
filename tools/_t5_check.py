# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
r = c.execute("SELECT id,name,path,subject,grade,question_count,answer_count,parse_status FROM resources WHERE id=16979").fetchone()
print(dict(r) if r else "没有卷 16979")
if r:
    n = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=16979").fetchone()[0]
    img = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=16979 AND stem LIKE '%【IMG:%'").fetchone()[0]
    ans = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=16979 AND has_answer=1").fetchone()[0]
    print("库内题 %d / 带公式图题干 %d / 有答案 %d" % (n, img, ans))
    for q in c.execute("SELECT seq,qtype,length(stem) L,has_answer,substr(stem,1,50) s FROM questions WHERE resource_id=16979 ORDER BY seq LIMIT 4"):
        print("  第%s %s 长%d 答%s | %s" % (q["seq"], q["qtype"], q["L"], q["has_answer"], q["s"].replace("\n", " ")))
