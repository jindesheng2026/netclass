# -*- coding: utf-8 -*-
"""C 族：选项里塞【思路点拨】/【解题过程】等解析块 → 截断并搬进 analysis"""
import sys, re, json
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_q7mc_bak'
MARKS = [u'【思路点拨】', u'【解题过程】', u'【解题步骤】', u'【分析】', u'【详解】', u'【解答】', u'【解析】', u'【点评】']

def cut(x):
    best = None
    for m in MARKS:
        p = (x or '').find(m)
        if p >= 0 and (best is None or p < best):
            best = p
    if best is None:
        return None, None
    return x[:best].rstrip(), x[best:].strip()

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("""select id,resource_id,seq,options,analysis from questions where pickable=1
                        and (options like '%思路点拨%' or options like '%解题过程%' or options like '%解题步骤%')""").fetchall()
    print('候选', len(rows))
    out, drop = [], []
    for qid, rid, seq, op, an in rows:
        try:
            lst = json.loads(op or '[]')
        except Exception:
            continue
        new, moved = [], []
        hit = False
        for x in lst:
            h, t = cut(x)
            if h is None:
                new.append(x)
            else:
                hit = True
                new.append(h)
                if t:
                    moved.append(t)
        if not hit:
            continue
        keep = [x for x in new if (x or '').strip()]
        if len(keep) < 2:
            drop.append((qid, rid, seq, op, an, new))
            continue
        add = '\n'.join(moved)
        nan = (an or '').strip()
        nan = (nan + '\n' + add).strip() if nan else add
        out.append((qid, rid, seq, op, json.dumps(new, ensure_ascii=False), an, nan, len(moved)))

    print('可截断', len(out), '| 截后有效项<2 须出池', len(drop))
    for o in out[:5]:
        print('\n#%s' % o[0])
        print('  旧 opts:', o[3][:120])
        print('  新 opts:', o[4][:120])
        print('  搬入解析', o[7], '块')
    for d in drop[:5]:
        print('\n[出池] #%s 截后剩 %r  原opts=%r' % (d[0], d[5], d[3][:90]))

    if APPLY:
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for o in out:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (o[0],))
            c.execute('update questions set options=?, analysis=? where id=?', (o[4], o[6], o[0]))
        for d in drop:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (d[0],))
            c.execute('update questions set pickable=0, opts_bad=1, txt_reason=? where id=?',
                      (u'选项里只剩解析块，题干选项全丢', d[0]))
        c.commit()
        print('\n[apply] 截断 %d、出池 %d，备份 %s' % (len(out), len(drop), BAK))
        print('池量:', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    else:
        print('\n[dry]')
