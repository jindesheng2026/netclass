# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))

def norm(a):
    if not a: return ''
    t=a.strip().strip('．。. ')
    t=t.replace('＜','<').replace('＞','>').replace('＝','=').replace('=','=')
    return t

rows=[]
with open(r'E:\jin\netclass\scratch\D32\单符号_候选.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rows.append(int(r['qid']))

cmp=re.compile(r'([A-Za-z0-9\)）]|²)\s*([<>＜＝=])\s*([0-9A-Za-z]|²)')
for qid in rows:
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q:
        print('#%d NOT FOUND'%qid); continue
    s=q['stem'] or ''; a=q['answer'] or ''
    flags=[]
    if qid in EX: flags.append('EX')
    if qid in gold: flags.append('golden')
    if qid in answ: flags.append('answers')
    if qid in mb: flags.append('manual')
    if not q['pickable']: flags.append('NOTPOOL')
    # 比较位上下文
    ctx=[]
    for m in cmp.finditer(s):
        i=m.start(); ctx.append(s[max(0,i-8):i+12].replace('\n',' '))
    print('#%d rid%d [%s] qt=%s ans=[%s] norm=[%s] 护栏=%s'%(
        qid,q['resource_id'],','.join(flags) or '-',q['qtype'],a,norm(a),','.join(flags)))
    for c in ctx: print('     cmp:',c)
    print('     ana_len=%d ans_len=%d'%(len(q['analysis'] or ''),len(a)))
db.close()
