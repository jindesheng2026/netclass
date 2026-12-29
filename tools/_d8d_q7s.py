import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
BATCH = list(range(738871, 738903))   # 七上 31 卷入的卷
q = """SELECT n.resource_id nrid, o.resource_id orid, COUNT(*) cnt
       FROM questions n JOIN question_fp fn ON fn.qid=n.id
       JOIN question_fp fo ON fo.fp=fn.fp JOIN questions o ON o.id=fo.qid
       WHERE n.resource_id BETWEEN 738871 AND 738902 AND o.resource_id NOT BETWEEN 738871 AND 738902
       GROUP BY 1,2"""
best, tot = {}, {}
for r in c.execute(q):
    nrid, orid, cnt = r['nrid'], r['orid'], r['cnt']
    tot[nrid] = tot.get(nrid, 0) + cnt
    if cnt > best.get(nrid, (0, None))[0]: best[nrid] = (cnt, orid)
hi = []
print('%-7s %-34s %4s %5s %7s  %s' % ('rid','卷名','题','撞旧','重合率','最像旧卷'))
S = {'高':0,'中':0,'低':0}
for rid in BATCH:
    r = c.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    if not r: continue
    nq = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    cnt, orid = best.get(rid, (0, None))
    onm = c.execute('SELECT name FROM resources WHERE id=?', (orid,)).fetchone()['name'] if orid else ''
    rt = 100.0 * cnt / max(nq, 1)
    S['高' if rt >= 50 else ('中' if rt >= 20 else '低')] += 1
    if rt >= 20: hi.append((rid, r['name'], nq, cnt, rt, orid, onm))
    print('%-7d %-34s %4d %5d %6.1f%%  %s' % (rid, r['name'][:34], nq, cnt, rt, ('%d %s' % (orid, onm[:26])) if orid else '-'))
print('\n分档: 高重合(>=50%%) %d 卷 / 中(20-50%%) %d 卷 / 低(<20%%) %d 卷' % (S['高'], S['中'], S['低']))
