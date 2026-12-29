import sqlite3, sys, csv, json, time, os
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
B7S = list(range(738871, 738903))
B7X = list(range(738903, 738918))
q = """SELECT n.resource_id nrid, o.resource_id orid, COUNT(*) cnt
       FROM questions n JOIN question_fp fn ON fn.qid=n.id
       JOIN question_fp fo ON fo.fp=fn.fp JOIN questions o ON o.id=fo.qid
       WHERE n.resource_id IN (%s) AND o.resource_id NOT IN (%s) GROUP BY 1,2"""
def best_of(ids):
    d = {}
    for r in c.execute(q % (','.join(map(str,ids)), ','.join(map(str,ids)))):
        if r['cnt'] > d.get(r['nrid'], (0,None))[0]: d[r['nrid']] = (r['cnt'], r['orid'])
    return d
rows = []
for tag, ids in (('七上', B7S), ('七下', B7X)):
    b = best_of(ids)
    for rid in ids:
        r = c.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
        if not r: continue
        nq = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
        cnt, oid = b.get(rid, (0, None))
        onm = c.execute('SELECT name FROM resources WHERE id=?', (oid,)).fetchone()['name'] if oid else ''
        rows.append(dict(batch=tag, rid=rid, name=r['name'], nq=nq, dup=cnt,
                         rate=round(100.0*cnt/max(nq,1),1), old_rid=oid or '', old_name=onm))
# 打卷级台账 same_src
bk = r'E:\jin\netclass\data\backup\D8D_同源台账_%s.json' % time.strftime('%Y%m%d_%H%M%S')
json.dump(rows, open(bk,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
hit = c.execute("SELECT rid FROM quality_flags WHERE flag='same_src' AND active=1").fetchall()
have = set(r[0] for r in hit)
n_new = 0
for x in rows:
    if x['rate'] >= 20 and x['rid'] not in have:
        c.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
                     VALUES(?,?,?,?,?,?,?,1)""",
                  (x['rid'], x['rid'], 'same_src', 2 if x['rate']>=50 else 1,
                   '与旧卷 %s 逐题同题 %d/%d（%.1f%%）' % (x['old_rid'], x['dup'], x['nq'], x['rate']),
                   time.strftime('%Y-%m-%d %H:%M:%S'), 'd8d'))
        n_new += 1
c.commit()
csvp = r'E:\jin\同源重复卷_20261209.csv'
with open(csvp, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['batch','rid','name','nq','dup','rate','old_rid','old_name'])
    w.writeheader(); w.writerows(rows)
print('台账新增 %d 条，备份 %s\nCSV %s' % (n_new, bk, csvp))
hi = [x for x in rows if x['rate']>=50]
print('高重合(>=50%%) 卷数: %d / %d' % (len(hi), len(rows)))
print('净增题合计: %d' % sum(x['nq']-x['dup'] for x in rows))
