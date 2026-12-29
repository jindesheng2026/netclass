import sqlite3, sys, json, os
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
bk = json.load(open(r'E:\jin\netclass\data\backup\D8D_入库_20261209_221528.json', encoding='utf-8'))['rows']
NEW = [b['rid'] for b in bk]
q = """SELECT n.resource_id nrid, o.resource_id orid, COUNT(*) cnt
       FROM questions n
       JOIN question_fp fn ON fn.qid=n.id
       JOIN question_fp fo ON fo.fp=fn.fp
       JOIN questions o ON o.id=fo.qid
       WHERE n.resource_id IN (%s) AND o.resource_id NOT IN (%s)
       GROUP BY 1,2""" % (','.join(map(str,NEW)), ','.join(map(str,NEW)))
best = {}
for r in c.execute(q):
    nrid, orid, cnt = r['nrid'], r['orid'], r['cnt']
    if cnt > best.get(nrid, (0,None))[0]: best[nrid] = (cnt, orid)
print('%-7s %-32s %4s %5s %7s  %s' % ('新rid','新卷名','新题','撞旧','重合率','最像的旧卷'))
for b in bk:
    rid = b['rid']; nq = b['nq']
    cnt, orid = best.get(rid, (0, None))
    onm = ''
    if orid: onm = c.execute('SELECT name FROM resources WHERE id=?', (orid,)).fetchone()['name']
    print('%-7d %-32s %4d %5d %6.1f%%  %s' % (rid, b['name'][:32], nq, cnt, 100.0*cnt/nq, ('%d %s' % (orid, onm[:30])) if orid else '-'))
