# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
def norm(s):
    s=re.sub(r'【IMG:[^】]*】','',s or '')
    s=re.sub(r'\s+','',s)
    return s
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    g=collections.defaultdict(list)
    rows=c.execute("select resource_id,seq,stem,answer,pickable,id from questions where pickable=1").fetchall()
    print('池内题',len(rows))
    for rid,seq,st,an,pk,qid in rows:
        n=norm(st)
        if len(n)<8: continue
        g[(rid,n[:80])].append((seq,an,pk,qid))
    dups={k:v for k,v in g.items() if len(v)>1}
    vols=len(set(k[0] for k in dups))
    extra=sum(len(v)-1 for v in dups.values())
    print('重复组',len(dups),'涉及卷',vols,'多余题数',extra)
    big=collections.Counter()
    for k,v in dups.items(): big[k[0]]+=len(v)-1
    print('重复最多的卷 top10:')
    for rid,n in big.most_common(10):
        nm=c.execute('select name,question_count from resources where id=?',[rid]).fetchone()
        print('  rid',rid,'多',n,'/',nm[1],(nm[0] or '')[:55])
    # 该卷
    print('--- 735892 重复情况 ---')
    n2=big.get(735892)
    print('  735892 多余',n2)
