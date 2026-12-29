# -*- coding: utf-8 -*-
"""修正 resources.answer_count（882 卷与实际不符）"""
import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = c.cursor()
cur.execute("create temp table _ag as select resource_id, count(*) n, sum(has_answer=1) a from questions group by resource_id")
n = cur.execute("""update resources set answer_count=coalesce((select a from _ag g where g.resource_id=resources.id),0)
   where coalesce(answer_count,0) <> coalesce((select a from _ag g where g.resource_id=resources.id),0)""").rowcount
c.commit()
print("修正 answer_count:", n, "卷")
print("复查不符:", cur.execute("select count(*) from resources r left join _ag g on g.resource_id=r.id where coalesce(r.answer_count,0)<>coalesce(g.a,0)").fetchone()[0])
