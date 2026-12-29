# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
con=sqlite3.connect(DB); cur=con.cursor()
def q(s): return cur.execute(s).fetchone()[0]
print("total",q("SELECT COUNT(*) FROM questions"))
print("opts_bad=1",q("SELECT COUNT(*) FROM questions WHERE opts_bad=1"))
print("cond_bad=1",q("SELECT COUNT(*) FROM questions WHERE cond_bad=1"))
print("has_answer=0",q("SELECT COUNT(*) FROM questions WHERE COALESCE(has_answer,0)=0"))
print("在池(ha1+pick1+final1+dup null+opts0)",q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
  WHERE q.has_answer=1 AND q.pickable=1 AND q.is_final=1 AND r.dup_of IS NULL AND COALESCE(q.opts_bad,0)=0"""))
print("pick=1",q("SELECT COUNT(*) FROM questions WHERE pickable=1"))
con.close()
