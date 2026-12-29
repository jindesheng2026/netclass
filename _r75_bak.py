# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
DB=r"data\app.db"
c=sqlite3.connect(DB,timeout=900000); c.row_factory=sqlite3.Row
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
c.execute("""CREATE TABLE IF NOT EXISTS _r75_bak(
 id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")

qid=1292774
r=c.execute("SELECT id,stem,answer FROM questions WHERE id=?",(qid,)).fetchone()
old_stem=r['stem']; old_ans=r['answer']

# 1) 参考数据补根号：3/10/19 前加 √()，并把折行合并到一行
new_stem=old_stem
new_stem=re.sub(r"参考数据\s*3\s*≈\s*1\.73[，,]\s*\n?\s*10\s*≈\s*3\.16[，,]\s*19\s*≈\s*4\.36",
                "参考数据 √(3)≈1.73，√(10)≈3.16，√(19)≈4.36", new_stem)
# 2) 答案首空上标 ³ → 3
new_ans=old_ans.replace("（1）³；10；9","（1）3；10；9")

print("OLD STEM:\n",repr(old_stem))
print("NEW STEM:\n",repr(new_stem))
print("OLD ANS:",repr(old_ans))
print("NEW ANS:",repr(new_ans))
assert "√(3)" in new_stem and "√(10)" in new_stem and "√(19)" in new_stem
assert "³" not in new_ans and "（1）3；10；9" in new_ans

c.execute("INSERT INTO _r75_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,"stem",old_stem,new_stem,ts))
c.execute("INSERT INTO _r75_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,"answer",old_ans,new_ans,ts))
c.execute("UPDATE questions SET stem=?,answer=? WHERE id=?",(new_stem,new_ans,qid))
c.commit(); c.close()
print("done")
