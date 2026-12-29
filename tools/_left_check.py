# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = lambda s: c.execute(s).fetchone()
print("资源:", q("SELECT COUNT(*) FROM resources")[0])
for st in ('pending','failed','noanswer','review','parsed'):
    print("  %-8s %d" % (st, q("SELECT COUNT(*) FROM resources WHERE parse_status='%s'" % st)[0]))
print("题:", q("SELECT COUNT(*) FROM questions")[0], " 可抽:", q("SELECT COUNT(*) FROM questions WHERE pickable=1")[0])
print("无答案卷题:", q("SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.parse_status='noanswer'")[0])
print("题干空<6:", q("SELECT COUNT(*) FROM questions WHERE length(trim(stem))<6")[0])
print("图>6:", q("SELECT COUNT(*) FROM questions WHERE pickable=0 AND (length(images)-length(replace(images,',',''))+1)>6")[0])
