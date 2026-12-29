# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
re_sec=re.compile(r'题型[一二三四五六七八九十]|[一二三四五六七八九十]+、[^\n，。]{2,18}（共\s*\d+\s*小题|（共\s*\d+\s*小题[；;]共\s*\d+\s*分）')
tail=[]; mid=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    s=q['stem'] or ''
    m=re_sec.search(s)
    if not m: continue
    if m.end()>=len(s)-6: tail.append(q)
    else: mid.append(q)
print('tail',len(tail),'mid',len(mid))
os.makedirs(r'E:\jin\netclass\scratch\D35',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D35\banner_tail.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qt','ans','tail40'])
    for q in tail:
        w.writerow([q['id'],q['resource_id'],q['qtype'],q['answer'],(q['stem'] or '')[-40:]])
for q in tail[:40]:
    print('#%d rid%s [%s]'%(q['id'],q['resource_id'],q['qtype']))
    print('   TAIL:',repr((q['stem'] or '')[-55:]))
db.close()
