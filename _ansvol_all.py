# -*- coding: utf-8 -*-
u"""全库答案卷内容扫描：不限卷名，按「答案段题占比」识别整卷=答案段"""
import sqlite3, sys, re, csv, collections, json, argparse, datetime
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--minq', type=int, default=3)
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db', timeout=300)
HEAD_ANS = re.compile(u'^\\s*(?:★\\s*)?(?:【\\s*(?:解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】|'
                      u'(?:解析|解答|答案|详解|分析|点评)[：:]|(?:解|答)[：:])')
FEN = re.compile(u'（\\s*\\d+(?:\\.\\d+)?\\s*分[，,）)]')
tot = collections.Counter()
ansn = collections.Counter()
qs = collections.Counter()
cur = c.execute("SELECT resource_id, substr(stem,1,80) FROM questions WHERE pickable=1")
for rid, st in cur:
    tot[rid] += 1
    s = st or u''
    ok = bool(HEAD_ANS.match(s)) or (len(FEN.findall(s)) >= 3 and not re.search(u'[？?]', s))
    if ok:
        ansn[rid] += 1
print(u'在池卷 %d，在池题 %d' % (len(tot), sum(tot.values())))
sus = []
for rid, n in tot.items():
    if n < a.minq:
        continue
    r = ansn.get(rid, 0) / float(n)
    if r >= 0.85:
        sus.append((rid, n, ansn.get(rid, 0), u'答案卷', round(r, 2)))
    elif r >= 0.6:
        sus.append((rid, n, ansn.get(rid, 0), u'疑似答案卷', round(r, 2)))
print(u'\n强答案卷(≥85%%): %d 卷 / %d 题' % (
    sum(1 for x in sus if x[3] == u'答案卷'), sum(x[1] for x in sus if x[3] == u'答案卷')))
print(u'疑似答案卷(60-85%%): %d 卷 / %d 题' % (
    sum(1 for x in sus if x[3] == u'疑似答案卷'), sum(x[1] for x in sus if x[3] == u'疑似答案卷')))
p = r'data\export\答案卷内容扫描_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'卷ID', u'在池题', u'答案段题', u'判定', u'比例'])
    for x in sorted(sus, key=lambda z: -z[1]):
        w.writerow(x)
print(u'清单 -> %s' % p)
if not a.apply:
    print(u'（dry run）')
    sys.exit(0)
now = datetime.datetime.now().isoformat(timespec='seconds')
bak = '_ansvol_bak_20261212'
c.execute('CREATE TABLE IF NOT EXISTS %s(rid INT, qid INT, payload TEXT, at TEXT)' % bak)
n_out = 0
for rid, n, na, v, r in sus:
    if v != u'答案卷':
        continue
    for row in c.execute("SELECT * FROM questions WHERE resource_id=? AND pickable=1", (rid,)):
        c.execute('INSERT OR REPLACE INTO %s(rid,qid,payload,at) VALUES(?,?,?,?)' % bak,
                  (rid, row['id'] if 'id' in row.keys() else row[0],
                   json.dumps(dict(row), ensure_ascii=False), now))
        c.execute('UPDATE questions SET pickable=0 WHERE id=?', (row['id'] if 'id' in row.keys() else row[0],))
        n_out += 1
    c.execute('UPDATE resources SET is_answer_key=1 WHERE id=?', (rid,))
    if n_out % 20000 == 0:
        c.commit()
c.commit()
print(u'\n已出池 %d 题' % n_out)
print(u'全库在池:', c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
