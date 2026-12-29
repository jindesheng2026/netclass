# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, datetime, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
DB=r"data\app.db"
c=sqlite3.connect(DB,timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
c.execute("""CREATE TABLE IF NOT EXISTS _r74_bak(
 id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

qid=1945589
r=c.execute("SELECT id,options,analysis FROM questions WHERE id=?",(qid,)).fetchone()
opts=json.loads(r['options'])
print("OLD OPTIONS:",opts)
# D 项剥离页眉/页码残文：保留开头的选项值
def clean_opt(t):
    # 去掉 " 页 ..." 之后的页眉残文；选项值可能是数字/字母短词
    t=re.split(r"\s*页\s*", t, maxsplit=1)[0].strip()
    return t
new_opts=[clean_opt(x) for x in opts]
print("NEW OPTIONS:",new_opts)

ana=r['analysis'] or ""
# 剥离末尾孤行「页」
new_ana="\n".join([ln for ln in ana.split("\n") if ln.strip()!="页"]).rstrip()
print("OLD ANA tail:",repr(ana[-30:]))
print("NEW ANA tail:",repr(new_ana[-30:]))

c.execute("INSERT INTO _r74_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
          (qid,"options",r['options'],json.dumps(new_opts,ensure_ascii=False),ts))
c.execute("INSERT INTO _r74_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
          (qid,"analysis",ana,new_ana,ts))
c.execute("UPDATE questions SET options=?,analysis=? WHERE id=?",
          (json.dumps(new_opts,ensure_ascii=False),new_ana,qid))
c.commit(); c.close()
print("done")
