# -*- coding: utf-8 -*-
"""复核：状态分布、notpaper 卷里是否还有题、抽题池、资料库搜答案文件、页面 200。"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
q = lambda s: c.execute(s).fetchall()
print("状态分布:", [tuple(x) for x in q("SELECT parse_status,COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC")])
print("题总数:", q("SELECT COUNT(*) FROM questions")[0][0])
print("has_answer=1:", q("SELECT COUNT(*) FROM questions WHERE has_answer=1")[0][0])
print("可抽且带答案:", q("SELECT COUNT(*) FROM questions WHERE pickable=1 AND has_answer=1")[0][0])
print("notpaper 卷里残留题:", q("SELECT COUNT(*) FROM resources r JOIN questions q ON q.resource_id=r.id WHERE r.parse_status='notpaper'")[0][0])
print("卷 6192:", [tuple(x) for x in q("SELECT question_count,answer_count,parse_status FROM resources WHERE id=6192")])
