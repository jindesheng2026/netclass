# -*- coding: utf-8 -*-
"""回切入库（68 卷暴涨卷）：先整体备份 _recut_bak，再逐卷 parse_one(force=True)。
用法：python _recut_apply.py 3              # 只跑前 3 卷
      python _recut_apply.py 3 apply        # 写库
      python _recut_apply.py all apply      # 全部 68 卷
"""
import sys, csv, time, os
sys.path.insert(0, r'E:\jin\netclass')
import db, ingest

APPLY = 'apply' in sys.argv[1:]
ARG = sys.argv[1] if sys.argv and sys.argv[1] != 'apply' else 'all'
RIDS = [int(r['rid']) for r in csv.DictReader(open(
    r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv', encoding='utf-8-sig'))]
LEDGER = r'E:\jin\netclass\data\export\回切入库台账_68卷_20261213.csv'
DONE = set()
if os.path.exists(LEDGER):
    for r in csv.DictReader(open(LEDGER, encoding='utf-8-sig')):
        DONE.add(int(r['rid']))
RIDS = [x for x in RIDS if x not in DONE]
if ARG != 'all':
    RIDS = RIDS[:int(ARG)]
os.environ['PARSE_QEDGE'] = '1'
os.environ['PARSE_SECT'] = '1'
print('剩 %d 卷（已入库 %d 卷跳过）' % (len(RIDS), len(DONE)))

if APPLY:
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=300000')
        c.execute('drop table if exists _recut_bak')
        c.execute('create table _recut_bak as select * from questions where resource_id in (%s)'
                  % ','.join('?' * len(RIDS)), RIDS)
        c.commit()
        print('备份 _recut_bak %d 行' % c.execute('select count(*) from _recut_bak').fetchone()[0])
else:
    print('DRY：只跑解析与判据，不写库')
    import parser, qa
    for rid in RIDS:
        with db.db() as c:
            r = dict(c.execute('select id,path,name,subject,grade,stage from resources where id=?', [rid]).fetchone())
            before = c.execute('select count(*), sum(pickable) from questions where resource_id=?', [rid]).fetchone()
        qs = parser.parse_resource(r)[1]
        clean = sum(1 for q in qs if not any(s == 1 for _a, s, _b in qa.check_q(q)))
        print('  rid=%s 库%s(可抽%s) → 新%d(clean %d)' % (rid, before[0], before[1], len(qs), clean))
    print('DRY 结束，未写库')
    raise SystemExit

rows = []
t0 = time.time()
for k, rid in enumerate(RIDS, 1):
    with db.db() as c:
        before = c.execute('select count(*), sum(pickable), sum(has_answer) from questions where resource_id=?', [rid]).fetchone()
        rc = c.execute('select question_count from resources where id=?', [rid]).fetchone()
    res = ingest.parse_one(rid, force=True)
    with db.db() as c:
        after = c.execute('select count(*), sum(pickable), sum(has_answer) from questions where resource_id=?', [rid]).fetchone()
    rows.append([rid, before[0] or 0, before[1] or 0, (rc[0] if rc else 0),
                 after[0] or 0, after[1] or 0, after[2] or 0, res.get('status'), res.get('count')])
    if k % 5 == 0 or k == len(RIDS):
        print('  %d/%d rid=%s 题%s→%s 可抽%s→%s 答案%s→%s [%s] %.0fs'
              % (k, len(RIDS), rid, before[0], after[0], before[1], after[1],
                 before[2], after[2], res.get('status'), time.time() - t0))

new = not os.path.exists(LEDGER)
with open(LEDGER, 'a', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    if new:
        w.writerow(['rid', '库题数_前', '可抽_前', 'resources.question_count', '库题数_后', '可抽_后', '有答案_后', 'status', 'count'])
    w.writerows(rows)
sum_b = sum(r[1] for r in rows); sum_a = sum(r[4] for r in rows)
ok_b = sum(r[2] for r in rows); ok_a = sum(r[5] for r in rows)
print('\n合计 题 %d → %d；可抽 %d → %d（%.1f 倍）；有答案 %d' % (
    sum_b, sum_a, ok_b, ok_a, ok_a * 1.0 / max(ok_b, 1), sum(r[6] for r in rows)))
with db.db() as c:
    print('全库池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0],
          '总题', c.execute('select count(*) from questions').fetchone()[0])
print('台账:', LEDGER)
