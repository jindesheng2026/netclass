# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
from collections import Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("""SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1""").fetchall()
# 单【答案】且 answer 与答案段文本不符
def ans_seg(stem):
    m=re.search(r'【答案】([^\n【]*)',stem or '')
    return m.group(1).strip() if m else None
bad=[]
for r in rows:
    seg=ans_seg(r['stem'])
    if seg is None: continue
    if (r['stem'] or '').count('【答案】')!=1: continue
    a=(r['answer'] or '').strip()
    if not a: continue
    # 答案段去除占位符后为空, 或 answer 不在答案段内
    if a and a not in seg and seg not in a:
        bad.append((r,seg))
print('单【答案】且 ANS 与答案段不符:',len(bad))
print('题型:',Counter(r['qtype'] for r,_ in bad))
print('analysis 空:',sum(1 for r,_ in bad if not (r['analysis'] or '').strip()))
for r,seg in bad[:15]:
    print('  #%d rid%s [%s] ans=%r 段=%r'%(r['id'],r['resource_id'],r['qtype'],r['answer'],seg[:30]))
db.close()
