# -*- coding: utf-8 -*-
r"""peek_mix.py —— 抽验「选项混入题干」，判断是真题干引用选项还是坐标错位"""
import sqlite3, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
blocked = {r[0] for r in c.execute('select rid from pool_block where coalesce(active,1)=1')}
n = 0
for r in c.execute("""select q.id,q.resource_id,q.seq,r.subject,q.stem,q.options
                      from questions q join resources r on r.id=q.resource_id
                      where q.pickable=1 order by random() limit 40000"""):
    if r['resource_id'] in blocked:
        continue
    s = r['stem'] or ''
    if ('A.' in s or 'A．' in s) and ('B.' in s or 'B．' in s) and ('C.' in s or 'C．' in s):
        print('--- #%d 卷%d %s seq%s' % (r['id'], r['resource_id'], r['subject'], r['seq']))
        print('  题干:', s.replace('\n', ' ')[:200])
        print('  选项:', (r['options'] or '')[:140])
        n += 1
        if n >= 6:
            break
c.close()
