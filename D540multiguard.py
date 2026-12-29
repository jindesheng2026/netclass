# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
g=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
an=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
EX={1203066,1202862,1048129,143400,807060}
rows=db.execute("SELECT id,resource_id rid,has_answer,stem,answer FROM questions WHERE pickable=1").fetchall()
multi=[]
for r in rows:
    stem=r['stem'] or ''
    if stem.count('【答案】')>=2:
        sig=len(re.findall(r'变式|例\s*\d|类型[一二三四五六七八九十]|方法总结|考点',stem))
        gd=r['id'] in g or r['id'] in an or r['id'] in mb or r['id'] in EX
        multi.append((r['id'],r['rid'],stem.count('【答案】'),sig,len(stem),gd,repr(r['answer'])))
long=[m for m in multi if m[4]>1500]
short=[m for m in multi if m[4]<=1500]
print('多答案总',len(multi),'长>1500',len(long),'短≤1500',len(short))
print('--- 短题(待甄别两问) ---')
for m in short: print(m)
print('--- 护栏命中 ---')
for m in multi:
    if m[5]: print(m)
db.close()
