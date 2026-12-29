# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
KW = ['答卷前','缺考标记','考生须知','保持卡面清洁','将答案写在答题卡','用2B铅笔','用2B 铅笔','答题卡上对应','本卷共','考试结束后只交','注意事项：','注意事项:']
W = " OR ".join("instr(stem,'%s')>0" % k for k in KW)
for lim in (150, 300):
    n = con.execute("select count(*) from questions where pickable=1 and length(stem)<%d and (%s)" % (lim, W)).fetchone()[0]
    print("短题干<%d 且含须知词：池内 %d" % (lim, n))
print("\n--- 池内命中全部（短<300）")
rows = con.execute("select id,resource_id,length(stem) L,substr(stem,1,110) s from questions where pickable=1 and length(stem)<300 and (%s)" % W).fetchall()
for r in rows:
    print("#%s (卷%s, %d字) %s" % (r['id'], r['resource_id'], r['L'], r['s'].replace("\n"," ")))
print("\n--- 答案无效 且 <200 字，池内")
rows = con.execute("select id,resource_id,length(stem) L,substr(stem,1,110) s from questions where pickable=1 and length(stem)<200 and instr(stem,'答案无效')>0").fetchall()
for r in rows:
    print("#%s (卷%s, %d字) %s" % (r['id'], r['resource_id'], r['L'], r['s'].replace("\n"," ")))
con.close()
