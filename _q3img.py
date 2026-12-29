# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db, app
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (1777822,1778954,1262099):
        r=c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,
                              rs.name,rs.subject,rs.grade,rs.path
                       from questions q join resources rs on rs.id=q.resource_id where q.id=?""",[qid]).fetchone()
        if not r:
            print('MISS',qid); continue
        print('='*100)
        print('id=%s rid=%s seq=%s qtype=%s pickable=%s grade=%s' % (r[0],r[1],r[2],r[3],r[9],r[12]))
        print('卷:',r[10])
        print('原卷:',r[13])
        print('--- stem ---'); print(r[4])
        print('--- options ---'); print(r[5])
        print('--- answer ---'); print(r[6])
        print('--- analysis ---'); print((r[7] or '')[:1200])
        print('--- images ---'); print(r[8])
        fns=[]
        try: fns=json.loads(r[8] or '[]')
        except Exception: pass
        for fn in fns:
            try:
                print('   %s -> %s' % (fn, app._img_px(r[1],fn)))
            except Exception as e:
                print('   %s -> ERR %s' % (fn,e))
        print()
