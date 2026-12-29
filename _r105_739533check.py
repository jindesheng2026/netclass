# -*- coding: utf-8 -*-
import csv, os, re, sqlite3, collections
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')) if r['资源id']=='739533']
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
MED=r'E:\jin\netclass\data\media\739533'
BAD=set('ìíîïÄÅ£³�')
def imgs(s): return re.findall(r'【IMG:([^】]*)】',s or '')
def exi(f): return os.path.exists(os.path.join(MED,f))
grp=collections.Counter(); detail=[]
for r in rows:
    q=r['题目id']; d=con.execute("SELECT seq,stem,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
    st,an,al=d['stem'] or '',d['answer'] or '',d['analysis'] or ''
    si,ai,li=imgs(st),imgs(an),imgs(al)
    miss=[f for f in si+ai+li if not exi(f)]
    sb=sum(c in BAD for c in st)
    ab=sum(c in BAD for c in an)
    # 分类
    if si or any(exi(f) for f in li):
        g='有图承载'
    elif sb>=3:
        g='题干坏码无图'
    else:
        g='其他'
    grp[g]+=1
    detail.append((q,d['seq'],g,sb,ab,len(si+ai+li),len(miss),an[:28]))
print('分组',dict(grp))
for x in detail[:20]:
    print(x)
con.close()
