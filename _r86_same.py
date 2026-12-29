# -*- coding: utf-8 -*-
import sqlite3, os, json, re
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
img=re.compile(r"【IMG:[^】]*】")
for x in c.execute("SELECT id,seq,qtype,stem,answer,analysis,images,has_answer,pickable FROM questions WHERE resource_id=738552 ORDER BY seq"):
    st=img.sub("",x['stem'] or "").strip()
    an=img.sub("",x['analysis'] or "").strip()
    flag="纯图" if st=="" else "有文本"
    print(x['id'],x['seq'],x['qtype'],"ha",x['has_answer'],"pk",x['pickable'],flag,
          "| ans",(x['answer'] or '')[:30],"| stem",st[:30])
c.close()
