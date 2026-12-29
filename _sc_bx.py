# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
B=re.compile(r'([a-zA-Z])([23])(?![0-9])([a-zA-Z])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.stem,q.options,q.answer,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'").fetchall()
    hit=[]; pat=collections.Counter()
    for qid,st,op,an,sj in rows:
        txt=' '.join([st or '',op or '',an or ''])
        ms=B.findall(txt)
        if not ms: continue
        # 同题该字母另一处无指数出现
        ok=any(re.search(r'(?<![a-zA-Z])%s(?![0-9a-zA-Z])'%re.escape(a),txt) for a,b,c in ms)
        if not ok: continue
        hit.append((qid,ms)); 
        for a,b,c in ms: pat[a+b+c]+=1
    print('数学 B族候选',len(hit))
    for k,n in pat.most_common(15): print('  ',k,n)
    print('--- 抽样 10 ---')
    for qid,ms in hit[:10]:
        r=c.execute('select stem from questions where id=?',[qid]).fetchone()
        print(' ',qid,ms,'|',(r[0] or '')[:120].replace('\n','\\n'))
