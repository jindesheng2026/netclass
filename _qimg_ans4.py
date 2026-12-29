# -*- coding: utf-8 -*-
"""残留 21 条：answer 中间黏「解答题（…）」标题，按首个标记截断"""
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qans4_bak'
MK = [u'解答题（', u'解答题(', u'解答题：']

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("""select id,seq,answer from questions where pickable=1
                        and (answer like '%解答题（%' or answer like '%解答题(%')
                        and (answer like '%小题%' or answer like '%满分%')""").fetchall()
    print('候选', len(rows))
    cut, empty, keep = [], [], []
    for qid, seq, an in rows:
        an = an or ''
        pos = min([p for p in (an.find(m) for m in MK) if p >= 0], default=-1)
        if pos < 0:
            keep.append((qid, seq, an)); continue
        head = an[:pos].strip()
        # 去掉尾部单单标点
        head = head.strip(u' ．。；,、')
        if not head or head in (u'．', u'。', u'；'):
            empty.append((qid, seq, an))
        else:
            cut.append((qid, seq, an, head))
    print('截断', len(cut), '| 清空', len(empty), '| 跳过', len(keep))
    for x in cut[:10]:
        print('\n#%s' % x[0])
        print('  旧:', x[2].replace('\n', ' ⏎ ')[:100])
        print('  新:', x[3].replace('\n', ' ⏎ ')[:100])
    for x in empty:
        print('\n[清空] #%s %r' % (x[0], x[2].replace('\n', ' ⏎ ')[:70]))
    for x in keep:
        print('\n[跳过] #%s %r' % (x[0], x[2].replace('\n', ' ⏎ ')[:70]))

    if APPLY:
        c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        for x in cut:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (x[0],))
            c.execute('update questions set answer=? where id=?', (x[3], x[0]))
        for x in empty:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (x[0],))
            c.execute('update questions set answer=?, has_answer=0 where id=?', ('', x[0]))
        c.commit()
        print('\n[apply] 截断 %d、清空 %d，备份 %s' % (len(cut), len(empty), BAK))
        print('残留:', c.execute("select count(*) from questions where pickable=1 and (answer like '%解答题（%' or answer like '%解答题(%') and (answer like '%小题%' or answer like '%满分%')").fetchone()[0])
    else:
        print('\n[dry]')
