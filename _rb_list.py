# -*- coding: utf-8 -*-
import sys, csv, re
sys.path.insert(0, r'E:\jin\netclass')
sys.argv=['x']
exec(open(r'E:\jin\netclass\_absorb_prune.py',encoding='utf-8').read().split('def main')[0])
import db
prune={}
with db.db() as c:
    for x in c.execute('select b.qid,b.rid,b.stem o,q.stem n from _absorb_bak b join questions q on q.id=b.qid').fetchall():
        w=bad(x['o'],x['n'])
        if w: prune[x['qid']]=(x['rid'],','.join(w),x['o'])
    for x in c.execute("select b.qid,b.rid,b.stem o from _absorb_bak b where b.rid in (737141,741426)").fetchall():
        prune.setdefault(x['qid'],(x['rid'],'字母灌入汉字/纯噪声',x['o']))
p=r'E:\jin\netclass\data\export\行切块吸附_已回滚清单_20261213.csv'
def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','qid','回滚原因','已恢复的原题干'])
    for qid,(rid,why,o) in sorted(prune.items()):
        w.writerow([rid,qid,why,clean(o)[:300]])
print('已回滚', len(prune), '->', p)
