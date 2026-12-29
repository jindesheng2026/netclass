# -*- coding: utf-8 -*-
import json, sqlite3
DB = r'E:\jin\netclass\data\app.db'
bak = json.load(open(r'E:\jin\netclass\data\backup\题干水印扩面_20261208_164737.json', encoding='utf-8'))
ids = [int(x['qid']) for x in bak if len(x['new']) < 14]
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
q = ','.join('?' * len(ids))
rows = con.execute('SELECT id, resource_id rid, pickable, length(stem) L FROM questions WHERE id IN (%s)' % q, ids).fetchall()
rids = sorted({r['rid'] for r in rows})
print('涉及卷', rids, '题数', len(rows), 'pickable=1 的', sum(1 for r in rows if r['pickable']))
for rid in rids:
    tot = con.execute('SELECT COUNT(*) c, AVG(length(stem)) a, MIN(length(stem)) mn, MAX(length(stem)) mx, SUM(pickable) p FROM questions WHERE resource_id=?', (rid,)).fetchone()
    nm = con.execute('SELECT name, path, parse_msg FROM resources WHERE id=?', (rid,)).fetchone()
    print('\n卷 %s  %r' % (rid, (nm['name'] if nm else '')[:60]))
    print('  path:', (nm['path'] if nm else '')[:120])
    print('  msg :', (nm['parse_msg'] if nm else '')[:120])
    print('  题 %d  pickable %d  stem 长度 min %d / avg %.1f / max %d'
          % (tot['c'], tot['p'] or 0, tot['mn'], tot['a'], tot['mx']))
    for r in con.execute('SELECT id, stem FROM questions WHERE resource_id=? AND length(stem)<14 ORDER BY sort_no' if False else 'SELECT id, stem FROM questions WHERE resource_id=? AND length(stem)<14', (rid,)):
        print('   #%d %r' % (r['id'], r['stem'][:60]))
