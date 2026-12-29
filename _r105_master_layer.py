# -*- coding: utf-8 -*-
import csv, os, re, sqlite3, collections
EXP=r'E:\jin\netclass\data\export'
p=os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv')
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('主清单题数',len(rows),'卷数',len({r['资源id'] for r in rows}))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
BAD=set('ìíîïÄÅ£³�')
def imgs(s): return re.findall(r'【IMG:([^】]*)】',s or '')
buck=collections.Counter(); pool=collections.Counter(); layer=collections.Counter()
bygrade=collections.Counter()
for r in rows:
    q=r['题目id']; rid=r['资源id']; bk=r['桶']
    d=con.execute("SELECT grade FROM resources WHERE id=?",(rid,)).fetchone()
    g=d['grade'] if d else '?'
    qd=con.execute("SELECT stem,answer,analysis,has_answer,pickable,is_final,opts_bad,images FROM questions WHERE id=?",(q,)).fetchone()
    if not qd: layer['库内缺失']+=1; continue
    poolok=qd['has_answer']==1 and qd['pickable']==1 and qd['is_final']==1 and (qd['opts_bad'] or 0)==0
    pool['在池' if poolok else '非在池']+=1
    bygrade[g]+=1
    buck[bk]+=1
    st=qd['stem'] or ''; an=qd['answer'] or ''; al=qd['analysis'] or ''
    sb=sum(c in BAD for c in st); ab=sum(c in BAD for c in an)
    hasimg=bool(imgs(st)) or bool(imgs(al))
    if sb>=3: L='题干坏码'
    elif ab>=3: L='答案坏码题干可读'
    elif hasimg: L='图承载'
    else: L='其他/解析残'
    layer[L]+=1
print('\n年级',dict(bygrade))
print('\n在池',dict(pool))
print('\n桶分布',dict(buck.most_common()))
print('\n分层',dict(layer))
con.close()
