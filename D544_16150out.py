# -*- coding: utf-8 -*-
import os,sys,sqlite3,json,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
KEEP={1057068,1057069,1057070,1057071,1057072,1057073,1057074}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
rows=con.execute('SELECT * FROM questions WHERE resource_id=16150 ORDER BY seq').fetchall()
def guard(qid):
    g=con.execute('SELECT count(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()['c']
    a=con.execute('SELECT count(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()['c']
    m=con.execute('SELECT count(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()['c']
    return g,a,m
out=[]; keep=[]
for r in rows:
    g,a,m=guard(r['id']); gd=(g+a+m>0) or r['id'] in EX
    if r['id'] in KEEP:
        keep.append((r['id'],gd)); continue
    out.append((r['id'],r['qtype'],r['has_answer'],gd,r['stem'][:38]))
print('KEEP',len(keep),'OUT',len(out))
print('--- OUT 护栏命中 ---')
for o in out:
    flag='★护栏' if o[3] else ''
    print(f"#{o[0]} {o[1]} ha={o[2]} {flag} {o[4]!r}")
print('--- KEEP 护栏 ---')
for k in keep: print(k)
con.close()
