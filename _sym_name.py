# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:([^】]+)】')
TYPE_NUM=re.compile(r'^p\d+_\d+\.(png|jpg|gif)$', re.I)
TYPE_X=re.compile(r'^p\d+_x\d+', re.I)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select resource_id,stem from questions where pickable=1 and stem like '%【IMG:%'").fetchall()
cnt=collections.Counter(); names=set(); numnames=set()
for rid,st in rows:
    for n in IMG.findall(st or ''):
        names.add(n)
        if TYPE_X.match(n): cnt['x段(公式碎片)']+=1
        elif TYPE_NUM.match(n): cnt['纯序号(num)']+=1; numnames.add(n)
        else: cnt['其他']+=1
print('唯一文件名',len(names))
print(cnt.most_common())
print('纯序号类唯一名',len(numnames))
print('样例',list(numnames)[:8])
