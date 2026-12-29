# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
LET=re.compile(r'^[ABCD]$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.answer,q.stem,q.options,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.qtype in ('solve','fill')").fetchall()
    print('solve/fill 池内',len(rows))
    hit=[]
    for qid,rid,seq,qt,an,st,op,subj in rows:
        a=re.sub(u'[\\s\\u3000]','',an or '').strip('.。')
        if LET.match(a): hit.append((qid,rid,seq,qt,a,st or '',op or '',subj))
    print('单字母答案',len(hit))
    print('qtype',collections.Counter(h[3] for h in hit))
    print('subject',collections.Counter(h[7] for h in hit).most_common(8))
    print('卷数',len({h[1] for h in hit}))
    haveopt=sum(1 for h in hit if re.search(u'[ABCD]\\s*[.．、]', h[5] or ''))
    print('题干内含 A./B. 样式',haveopt)
    import csv
    p=r'E:\jin\netclass\data\export\qtype误标_单选题_清单_20261213.csv'
    def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','答案','题干含选项','题干前80','选项字段'])
        for h in sorted(hit,key=lambda x:(x[1],x[2])):
            w.writerow([h[0],h[1],h[2],h[3],h[4],'Y' if re.search(u'[ABCD]\\s*[.．、]',h[5] or '') else 'N',clean((h[5] or '')[:80].replace(chr(10),' ')),clean((h[6] or '')[:40])])
    print('台账',p)
