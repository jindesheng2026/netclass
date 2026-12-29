# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 有效字符: 汉字/数字/字母, 剔除序号①②③④、括号、标点、空白、题干占位符
pat=re.compile(r'[①②③④⑤⑥⑦⑧⑨⑩（）()\[\]【】、，。；：:．.．/＿_\-\s]')
def eff(s):
    return pat.sub('',s or '')
rows=db.execute("""SELECT id,resource_id,qtype,answer,analysis FROM questions
    WHERE pickable=1 AND has_answer=1 AND answer IS NOT NULL AND answer<>''""").fetchall()
buckets={'0char':[],'1char':[]}
for r in rows:
    e=eff(r['answer'])
    if len(e)==0: buckets['0char'].append(r)
    elif len(e)==1: buckets['1char'].append(r)
print('在池 has_answer=1 总题:',len(rows))
print('塌陷 0 有效字符:',len(buckets['0char']))
print('塌陷 1 有效字符:',len(buckets['1char']))
for k,rs in buckets.items():
    print('\n==',k,'题型分布 ==')
    from collections import Counter
    print(Counter(r['qtype'] for r in rs))
    print(' rid 聚合 top:',Counter(r['resource_id'] for r in rs).most_common(8))
    print(' analysis 非空:',sum(1 for r in rs if (r['analysis'] or '').strip()))
    for r in rs[:12]:
        print('  #%d rid%s [%s] ans=%r ana=%r'%(r['id'],r['resource_id'],r['qtype'],r['answer'],(r['analysis'] or '')[:30]))
db.close()
