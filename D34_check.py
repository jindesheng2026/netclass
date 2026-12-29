# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=db.execute("SELECT * FROM questions WHERE id=1923123").fetchone()
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
print('pickable',q['pickable'],'has_answer',q['has_answer'],'护栏','EX' if q['id'] in EX else '-','gold' if q['id'] in gold else '-','ans' if q['id'] in answ else '-','mb' if q['id'] in mb else '-')
r=db.execute("SELECT path FROM resources WHERE id=736603").fetchone()
doc=fitz.open(r['path'])
lens=[len(p.get_text().strip()) for p in doc]
print('文本层非空页数',sum(1 for x in lens if x>0),'/',len(lens),'样例页长度',lens[:5])
# 找含 m 的页
for i,p in enumerate(doc):
    t=p.get_text()
    if 'm' in t or '方程' in t:
        if '方程' in t: print('页',i+1,'有方程文本,len',len(t)); break
doc.close(); db.close()
