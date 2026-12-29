# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import app, db
IMG=re.compile(r'【IMG:[^】]*】')
hit=[]; n=0
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select q.id,q.resource_id,q.stem from questions q join resources rs on rs.id=q.resource_id
                      where q.pickable=1 and rs.subject like '%数学%' and q.stem like '%【IMG:%'
                      order by q.id limit 600""").fetchall()
for qid,rid,st in rows:
    if not st: continue
    fns=[m.group(0)[5:-1] for m in IMG.finditer(st)]
    if not fns or len(fns)>3: continue
    if not app._figure_hint(st): continue
    n+=1
    ok=False
    for fn in fns:
        try:
            pw,ph=app._img_px(rid,fn)
        except Exception: continue
        if pw>=160 and 0<ph<=80 and pw/float(ph)>=2.0: ok=True; break
    if ok: hit.append((qid,pw,ph))
print('抽样题干含IMG且图≤3且figure_hint 的题数:',n)
print('其中命中「细长条放大」:',len(hit))
for x in hit[:12]: print('  ',x)
