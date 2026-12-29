# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
PURE = ['答卷前','保持卡面清洁','缺考标记','考生须知','密封线','考试结束后只交','注意事项：',
        '注意事项:','写在试卷上无效','答案写在试卷上无效','填涂在答题卡','答在答题卡']
A = "(" + " OR ".join("instr(substr(stem,1,80),'%s')>0" % k for k in PURE) + ")"
CARD = "(" + " OR ".join("instr(substr(stem,1,80),'%s')>0" % k for k in ('答题卡','机读卡','答题区','信息点')) + ")"
ACT = "(" + " OR ".join("instr(substr(stem,1,80),'%s')>0" % k for k in ('涂黑','2B','2 B','涂填','填涂','作答','无效','选择题答')) + ")"
W = "((%s) OR (%s AND %s))" % (A, CARD, ACT)
n = con.execute("select count(*) from questions where pickable=1 and length(stem)<320 and " + W).fetchone()[0]
print("精修判据：池内命中", n)
print("\n--- 明细")
for r in con.execute("select id,resource_id,length(stem) L,substr(stem,1,95) s from questions where pickable=1 and length(stem)<320 and " + W):
    print("#%s (卷%s %d字) %s" % (r['id'], r['resource_id'], r['L'], r['s'].replace("\n"," ")))
con.close()
