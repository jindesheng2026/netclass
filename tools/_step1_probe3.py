# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
KW = ['答卷前','缺考标记','考生须知','保持卡面清洁','将答案写在答题卡','用2B铅笔','用2B 铅笔',
      '答题卡上对应','本卷共','考试结束后只交','注意事项：','注意事项:','写在试卷上无效',
      '涂黑','密封线']
head = "(" + " OR ".join("instr(substr(stem,1,80),'%s')>0" % k for k in KW) + ")"
n = con.execute("select count(*) from questions where pickable=1 and length(stem)<320 and " + head).fetchone()[0]
print("前80字含须知词 且 <320 字：池内", n)
print("\n--- 池内命中明细")
for r in con.execute("select id,resource_id,length(stem) L,substr(stem,1,100) s from questions where pickable=1 and length(stem)<320 and " + head):
    print("#%s (卷%s %d字) %s" % (r['id'], r['resource_id'], r['L'], r['s'].replace("\n"," ")))
con.close()
