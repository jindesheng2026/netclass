# -*- coding: utf-8 -*-
import sqlite3, os, sys, io, re, time
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
APPLY="--apply" in sys.argv; QID=2203144
# 尾部错位方程组残片：行首 í/ì/ï/Ä 开头、含 = 与 x/y 的碎片段
TAIL=re.compile(r"\n?\s*[ìíïÄ][^\n]*[=xy][^\n]*$")
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=120)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
q=con.execute("SELECT * FROM questions WHERE id=?",(QID,)).fetchone()
stem=q['stem'] or ''
new=TAIL.sub("",stem).rstrip()
aln=re.sub(r"【IMG:[^】]+】","",new)
errs=[]
if len(re.sub(r"\s","",aln))<12: errs.append("正文过短")
if "二元一次方程组" not in new: errs.append("概念主体丢失")
if re.search(r"[ìíï]|Ä\s*[x y]",new): errs.append("碎片残留")
print("旧:",repr(stem)); print("新:",repr(new))
print("护栏:",errs or "无")
if errs: print("中止"); con.close(); sys.exit(1)
if not APPLY: print("DRY"); con.close(); sys.exit(0)
now=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
 qid INTEGER,rid INTEGER,act TEXT,field TEXT,old_val TEXT,at TEXT)""")
con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",(QID,q['resource_id'],"stem_tail_frag","stem",stem,now))
con.execute("UPDATE questions SET stem=? WHERE id=?",(new,QID))
con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
            (QID,q['resource_id'],"OUTFIX","d486_stem_tail","截去题干尾部错位方程组残片",2,now))
con.commit()
print("已写库")
con.close()
