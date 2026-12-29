# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row

def guard(qid):
    g=con.execute('SELECT count(*) c FROM golden_truth WHERE qid=?',(qid,)).fetchone()['c']
    a=con.execute('SELECT count(*) c FROM answers WHERE question_id=?',(qid,)).fetchone()['c']
    m=con.execute('SELECT count(*) c FROM manual_block WHERE qid=?',(qid,)).fetchone()['c']
    return g+a+m

for rid in (735246,16150):
    rows=con.execute('SELECT id,qtype,pickable,has_answer,stem,answer,analysis,options FROM questions WHERE resource_id=?',(rid,)).fetchall()
    pool=[r for r in rows if r['pickable']==1]
    g=[r for r in pool if guard(r['id'])>0]
    print('='*60)
    print(f'rid{rid}: 总{len(rows)} 在池{len(pool)} 护栏在池{len(g)}')
    for r in rows[:6]:
        print(f"  #{r['id']} pick={r['pickable']} {r['qtype']} ha={r['has_answer']} stem={r['stem'][:50]!r} ans={r['answer'][:30]!r}")

# 桶C: 详解段/思路分析标签混入题干（在池）
print('='*60,'\n详解段标签混入题干 摸底（在池 pickable=1）')
tags=['思路分析','名师详解','名师点睛','【解题过程】','【解题步骤】','【解答】','【分析】','【详解】']
for tag in tags:
    n=con.execute("SELECT count(*) c FROM questions WHERE pickable=1 AND stem LIKE ?",(f'%{tag}%',)).fetchone()['c']
    print(f'  {tag}: {n}')
con.close()
