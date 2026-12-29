# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
os.chdir(r"E:\jin\netclass")
APPLY = '--apply' in sys.argv
DB = r"data\app.db"
c = sqlite3.connect(DB, timeout=900)
c.execute("PRAGMA busy_timeout=900000")
c.execute("""CREATE TABLE IF NOT EXISTS _r33_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
qid = 1953306
stem, ana = c.execute("SELECT stem,analysis FROM questions WHERE id=?", (qid,)).fetchone()

def rebuild_stem(s):
    lines = s.split("\n"); out=[]; i=0
    while i < len(lines):
        up=lines[i].strip()
        if i+2 < len(lines):
            mid,dn=lines[i+1].strip(),lines[i+2].strip()
            if up=="650 400" and dn=="2x -3 x" and "解法一" in mid:
                out.append("解法一：所列出的方程为 (650)/(2x-3) = (400)/(x) ；"); i+=3; continue
            if up=="650 400" and dn=="x x" and "解法二" in mid:
                out.append("解法二：所列出的方程为 (650)/(x) = 2×(400)/(x) - 3 ．"); i+=3; continue
        out.append(lines[i]); i+=1
    return "\n".join(out)

def rebuild_ana(s):
    lines=s.split("\n"); out=[]; i=0
    while i < len(lines):
        up=lines[i].strip()
        if i+2 < len(lines):
            mid,dn=lines[i+1].strip(),lines[i+2].strip()
            if up=="650 400" and dn=="2x -3 x" and mid.startswith("="):
                out.append("(650)/(2x-3) = (400)/(x) ，"); i+=3; continue
            if up=="650 400" and dn=="x x" and mid.startswith("="):
                out.append("(650)/(x) = 2×(400)/(x) - 3 ，"); i+=3; continue
        out.append(lines[i]); i+=1
    while out and out[-1].strip() in ("","页"): out.pop()
    return "\n".join(out)

new_stem, new_ana = rebuild_stem(stem), rebuild_ana(ana)
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

if not APPLY:
    print("dry-run，加 --apply 写库"); c.close(); sys.exit()

c.execute("INSERT INTO _r33_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)", (qid,"stem",stem,new_stem,ts))
c.execute("INSERT INTO _r33_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)", (qid,"analysis",ana,new_ana,ts))
c.execute("UPDATE questions SET stem=?, analysis=? WHERE id=?", (new_stem,new_ana,qid))
c.commit()
print("已写库 #%d：stem/analysis 各 1 条备份到 _r33_bak" % qid)
r=c.execute("SELECT pickable,is_final,opts_bad,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
print("标志位:", r)
c.close()
