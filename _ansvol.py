# -*- coding: utf-8 -*-
u"""答案卷误判专项：逐卷算「答案段题比例」，判答案卷/混合卷/正常卷"""
import sqlite3, sys, re, csv, argparse, collections, json, datetime
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db', timeout=300)
c.row_factory = sqlite3.Row
HEAD_ANS = re.compile(u'^\\s*(?:★\\s*)?(?:【\\s*(?:解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】|'
                      u'(?:解析|解答|答案|详解|分析|点评)[：:]|(?:解|答)[：:])')
FEN = re.compile(u'（\\s*\\d+(?:\\.\\d+)?\\s*分[，,）)]')

def ans_like(stem):
    s = stem or u''
    if HEAD_ANS.search(s):
        return True
    if len(FEN.findall(s)) >= 2 and not re.search(u'[？?]', s):
        return True
    return False

rids = [r[0] for r in c.execute(
    "SELECT id FROM resources WHERE is_answer_key=0 AND name LIKE '%答案%'").fetchall()]
print(u'待判卷 %d' % len(rids))
tot = collections.Counter()
ansn = collections.Counter()
rows = c.execute("SELECT q.resource_id AS rid, q.stem FROM questions q "
                 "JOIN resources r ON r.id=q.resource_id "
                 "WHERE r.is_answer_key=0 AND r.name LIKE '%答案%' AND q.pickable=1").fetchall()
print(u'在池题 %d' % len(rows))
for r in rows:
    tot[r['rid']] += 1
    if ans_like(r['stem']):
        ansn[r['rid']] += 1
res = []
for rid in rids:
    n = tot.get(rid, 0); na = ansn.get(rid, 0)
    if n == 0:
        res.append((rid, 0, 0, u'无在池题'))
        continue
    ratio = na / float(n)
    v = u'答案卷' if ratio >= 0.6 else (u'混合卷' if ratio >= 0.2 else u'正常卷')
    res.append((rid, n, na, v))
print(u'判定分布：%s' % dict(collections.Counter(r[3] for r in res)))
print(u'答案卷整卷出池 %d 题；混合卷答案段题 %d 题' % (
    sum(r[1] for r in res if r[3] == u'答案卷'),
    sum(r[2] for r in res if r[3] == u'混合卷')))
p = r'data\export\答案卷判定清单_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'卷ID', u'在池题', u'答案段题', u'判定'])
    for r in res:
        w.writerow(r)
print(u'清单 -> %s' % p)
if not a.apply:
    print(u'（dry run）')
    sys.exit(0)
now = datetime.datetime.now().isoformat(timespec='seconds')
bak = '_ansvol_bak_20261212'
c.execute('CREATE TABLE IF NOT EXISTS %s(rid INT, qid INT, payload TEXT, at TEXT)' % bak)
n_out = 0
for rid, n, na, v in res:
    if v == u'答案卷':
        for r in c.execute("SELECT * FROM questions WHERE resource_id=? AND pickable=1", (rid,)):
            c.execute('INSERT OR REPLACE INTO %s(rid,qid,payload,at) VALUES(?,?,?,?)' % bak,
                      (rid, r['id'], json.dumps(dict(r), ensure_ascii=False), now))
            c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
            n_out += 1
        c.execute('UPDATE resources SET is_answer_key=1 WHERE id=?', (rid,))
    elif v == u'混合卷':
        for r in c.execute("SELECT * FROM questions WHERE resource_id=? AND pickable=1", (rid,)):
            if ans_like(r['stem']):
                c.execute('INSERT OR REPLACE INTO %s(rid,qid,payload,at) VALUES(?,?,?,?)' % bak,
                          (rid, r['id'], json.dumps(dict(r), ensure_ascii=False), now))
                c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
                n_out += 1
    if n_out % 20000 == 0:
        c.commit()
c.commit()
print(u'\n已出池 %d 题，备份 %s' % (n_out, bak))
print(u'全库在池:', c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
