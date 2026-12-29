# -*- coding: utf-8 -*-
"""A 类：教案标注「考查目的/考查意图/命题意图」黏在题干或选项尾部 → 从该处截断"""
import sys, re, json
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_q6note_bak'
MARK = re.compile(u'(考查目的|考查意图|命题意图|设计意图)[：:]')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("""select id,resource_id,seq,stem,options from questions where pickable=1
                        and (options like '%考查目的%' or options like '%考查意图%' or options like '%命题意图%'
                             or stem like '%考查目的%' or stem like '%考查意图%' or stem like '%命题意图%')""").fetchall()
    print('候选', len(rows))
    out = []
    for qid, rid, seq, st, op in rows:
        ns, nop = st, op
        chg = []
        if st and MARK.search(st):
            ns = MARK.split(st)[0].rstrip()
            chg.append('stem')
        if op and MARK.search(op):
            try:
                lst = json.loads(op)
            except Exception:
                lst = None
            if lst is not None:
                lst2 = [MARK.split(x)[0].rstrip() if (x and MARK.search(x)) else x for x in lst]
                nop = json.dumps(lst2, ensure_ascii=False)
                chg.append('options')
            else:
                nop = MARK.split(op)[0].rstrip()
                chg.append('options-raw')
        if ns != st or nop != op:
            out.append((qid, rid, seq, st, ns, op, nop, ','.join(chg)))
    drop = [o for o in out if len((o[4] or '').strip()) < 6]
    print('截断后过短须出池:', len(drop))
    for d in drop[:6]:
        print('  #%s 剩 %r' % (d[0], (d[4] or '')[:40]))
    out = [o for o in out if len((o[4] or '').strip()) >= 6]
    print('可截断', len(out))
    for o in out[:6]:
        print('\n#%s [%s]' % (o[0], o[7]))
        print('  旧:', (o[4] or '').replace('\n', ' ⏎ ')[-90:])
        print('  新:', (o[4] or '').replace('\n', ' ⏎ ')[-60:])

    # B 类重扫：空格+单数字出现 ≥3 次且在项尾
    pat = re.compile(u'(?:\\s[0-9]){3,}\\s*$')
    b = c.execute("select id,resource_id,seq,options from questions where pickable=1 and options like '% %'").fetchall()
    bh = []
    for r in b:
        try:
            op2 = json.loads(r[3] or '[]')
        except Exception:
            continue
        if any(pat.search(x or '') for x in op2):
            bh.append(r)
    print('\nB 选项尾「空格+单数字」≥3:', len(bh), '/ 候选', len(b))
    for r in bh[:5]:
        print('  #%s %s' % (r[0], (r[3] or '')[:100]))

    if APPLY:
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for o in out:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (o[0],))
            c.execute('update questions set stem=?, options=? where id=?', (o[4], o[6], o[0]))
        for d in drop:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (d[0],))
            c.execute('update questions set pickable=0, txt_bad=1, txt_reason=? where id=?',
                      (u'截断教案标注后无题干', d[0]))
        c.commit()
        print('\n[apply] 截断 %d 题、出池 %d 题，备份 %s' % (len(out), len(drop), BAK))
    else:
        print('\n[dry]')
