# -*- coding: utf-8 -*-
"""答案卷卷级标记：resources.is_answer_key
判据两路取并集：
  A. 卷内 ans_paper 命中率 ≥ 80%（且题数 ≥5）——整卷题干缺失、只存答案
  B. v8 纯答案卷判定表里的卷（data\\export\\纯答案卷_识别v8_*.csv）
--apply 写库，否则只统计。
"""
import sqlite3, os, csv, glob, sys
ROOT = r'E:\jin\netclass'
con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
con.row_factory = sqlite3.Row

cols = [c[1] for c in con.execute('PRAGMA table_info(resources)')]
print('is_answer_key 列存在：', 'is_answer_key' in cols)

# ---- A. ans_paper 覆盖率 ----
fa = {}
for x in con.execute("""SELECT rid, COUNT(*) n FROM quality_flags
                        WHERE flag='ans_paper' AND active=1 GROUP BY rid"""):
    fa[x['rid']] = x['n']
tot = {}
for x in con.execute('SELECT resource_id rid, COUNT(*) n FROM questions GROUP BY resource_id'):
    tot[x['rid']] = x['n']
A = {rid for rid, n in fa.items()
     if tot.get(rid, 0) >= 5 and n / tot[rid] >= 0.8}
print('A 路（ans_paper ≥80%%）：%d 卷' % len(A))

# ---- B. v8 判定表 ----
B = set()
csvs = glob.glob(os.path.join(ROOT, 'data', 'export', '纯答案卷_识别v8_*.csv'))
if csvs:
    p = sorted(csvs)[-1]
    with open(p, encoding='utf-8-sig') as f:
        rd = csv.DictReader(f)
        print('\nv8 表列名：', rd.fieldnames[:12])
        keycol = next((c for c in rd.fieldnames if c in ('卷id', '卷ID', '资源ID', 'rid', 'id')), None)
        verdict = next((c for c in rd.fieldnames if '判定' in (c or '') or '结论' in (c or '')), None)
        print('用列：id=%r 判定=%r' % (keycol, verdict))
        for row in rd:
            v = (row.get(verdict) or '')
            if keycol and row.get(keycol, '').strip().isdigit():
                if ('答案' in v and '非' not in v) or v.strip() in ('是', 'Y', '1', 'True'):
                    B.add(int(row[keycol]))
print('B 路（v8 判答案卷）：%d 卷' % len(B))

ALL = A | B | {53640}
print('并集：%d 卷；其中 53640 在 A=%s B=%s' % (len(ALL), 53640 in A, 53640 in B))
print('这些卷的 parse_status 分布:')
for x in con.execute("""SELECT r.parse_status, COUNT(*) c FROM resources r
                        WHERE r.id IN (%s) GROUP BY r.parse_status""" % ','.join(map(str, ALL))):
    print('   %-12r %d' % (x['parse_status'], x['c']))
print('\n这些卷里还有多少题在池（会被抽中）:')
inpool = con.execute("""SELECT COUNT(*) FROM questions WHERE pickable=1
                        AND resource_id IN (%s)""" % ','.join(map(str, ALL))).fetchone()[0]
print('   pickable=1 共', inpool, '题')
for x in con.execute("""SELECT resource_id, COUNT(*) c FROM questions WHERE pickable=1
                        AND resource_id IN (%s) GROUP BY resource_id ORDER BY c DESC LIMIT 10"""
                    % ','.join(map(str, ALL))):
    nm = con.execute('SELECT name FROM resources WHERE id=?', (x['resource_id'],)).fetchone()
    print('   rid%-7d 在池 %-4d %s' % (x['resource_id'], x['c'], (nm['name'] if nm else '')[:44]))

print('\n样本 12 卷:')
for rid in list(ALL)[:12]:
    r = con.execute('SELECT name, parse_status FROM resources WHERE id=?', (rid,)).fetchone()
    print('   %-7d %-10s %s' % (rid, r['parse_status'] if r else '?', (r['name'] if r else '缺')[:46]))

if '--apply' in sys.argv:
    if 'is_answer_key' not in cols:
        con.execute('ALTER TABLE resources ADD COLUMN is_answer_key INTEGER DEFAULT 0')
        print('\n已加列 is_answer_key')
    con.executemany('UPDATE resources SET is_answer_key=1 WHERE id=?', [(rid,) for rid in ALL])
    # 答案卷的题一律出池（本来大多已出池，这里兜底）
    n0 = con.execute("""UPDATE questions SET pickable=0 WHERE resource_id IN (%s) AND pickable=1"""
                     % ','.join(map(str, ALL))).rowcount
    print('从池中摘出', n0, '题')
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,source,active)
                   VALUES(0,53640,'answer_key_volume',2,
                          '纯答案卷：719 题全是「原式=值」答案行，题干缺失，仅作答案值集合用，彻底不入池',
                          'D257',1)
                   ON CONFLICT(qid,flag) DO UPDATE SET detail=excluded.detail, active=1""")
    con.commit()
    print('已写库：is_answer_key=1 共',
          con.execute('SELECT COUNT(*) FROM resources WHERE is_answer_key=1').fetchone()[0], '卷')
    print('53640 →', con.execute('SELECT is_answer_key, parse_status FROM resources WHERE id=53640').fetchone()[:])
