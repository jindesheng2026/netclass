# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))

# qid: [(old,new), ...]  指数括号还原
FIX={
 1064934:[('x^m²-5','x^(m²-5)'),('x^m²﹣5','x^(m²-5)')],
 1064936:[('x^m²-2','x^(m²-2)'),('x^m²﹣2','x^(m²-2)')],
 1250977:[('x^m²-2','x^(m²-2)'),('x^m²﹣2','x^(m²-2)')],
 1247508:[('x^m²-2m+2','x^(m²-2m+2)')],
 1740049:[('x^m²−2m+2','x^(m²−2m+2)')],
 1738708:[('x^m²−2','x^(m²−2)')],
 1740764:[('x^m²−2m−1','x^(m²−2m−1)')],
 1740765:[('x^m²−5m+8','x^(m²−5m+8)')],
 2189020:[('x^k²−3k+2','x^(k²−3k+2)')],
}
for qid,pairs in FIX.items():
    q=db.execute("SELECT id,resource_id,stem,analysis,answer,pickable FROM questions WHERE id=?",(qid,)).fetchone()
    guard=[]
    if qid in EX: guard.append('EX')
    if qid in gold: guard.append('GOLDEN')
    if qid in answ: guard.append('ANSWERS')
    if qid in mb: guard.append('MANUAL')
    print('='*60)
    print('#%d rid%d pick=%s guard=%s ans=[%s]'%(qid,q['resource_id'],q['pickable'],guard or '无',q['answer']))
    for fld in ['stem','analysis']:
        v=q[fld] or ''
        nv=v
        for o,n in pairs: nv=nv.replace(o,n)
        if nv!=v:
            print('  [%s] 前: %s'%(fld,v[:110].replace(chr(10),' ')))
            print('  [%s] 后: %s'%(fld,nv[:110].replace(chr(10),' ')))
        else:
            print('  [%s] 无匹配串: %s'%(fld,v[:80].replace(chr(10),' ')))
db.close()
