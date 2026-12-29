# -*- coding: utf-8 -*-
"""68 卷暴涨卷 dry 入库评估：重切后逐题过 quality_gate（qa.check_q），不写库。
看新题的 clean / warn / block 比例，与库内现有题的 pickable 比例对比。
"""
import sys, os, csv, time
sys.path.insert(0, r'E:\jin\netclass')
import db, parser, qa

RIDS = [int(r['rid']) for r in csv.DictReader(open(
    r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv', encoding='utf-8-sig'))]
print('卷数', len(RIDS))
os.environ['PARSE_QEDGE'] = '1'
os.environ['PARSE_SECT'] = '1'

rows = []
T = {'new_q': 0, 'new_clean': 0, 'new_warn': 0, 'new_block': 0, 'new_ans': 0,
     'old_q': 0, 'old_ok': 0, 'new_uniq': 0}
t0 = time.time()
for k, rid in enumerate(RIDS, 1):
    with db.db() as c:
        r = dict(c.execute('select id,path,name,subject,grade,stage from resources where id=?', [rid]).fetchone())
        old = c.execute('select count(*), sum(pickable) from questions where resource_id=?', [rid]).fetchone()
    try:
        qs = parser.parse_resource(r)[1]
    except Exception as e:
        print('rid=%s 解析异常 %s' % (rid, e)); continue
    seen = set(); uniq = []
    for q in qs:
        key = (q.get('stem') or '').strip()[:60]
        if key and key in seen:
            continue
        seen.add(key); uniq.append(q)
    cl = wn = bk = 0; ans = 0
    for q in uniq:
        f = qa.check_q(q)
        blk = any(s == 1 for _fl, s, _d in f)
        wrn = any(s == 2 for _fl, s, _d in f)
        if blk: bk += 1
        elif wrn: wn += 1
        else: cl += 1
        if q.get('has_answer'): ans += 1
    T['new_q'] += len(qs); T['new_uniq'] += len(uniq)
    T['new_clean'] += cl; T['new_warn'] += wn; T['new_block'] += bk; T['new_ans'] += ans
    T['old_q'] += old[0] or 0; T['old_ok'] += old[1] or 0
    rows.append([rid, (r.get('name') or '')[:40], old[0] or 0, old[1] or 0,
                 len(qs), len(uniq), cl, wn, bk, ans])

print('用时 %.0fs' % (time.time() - t0))
print('库内题 %d（可抽 %d，%.0f%%）' % (T['old_q'], T['old_ok'], T['old_ok'] * 100.0 / max(T['old_q'], 1)))
print('新切题 %d → 去重 %d（%.1f 倍）' % (T['new_q'], T['new_uniq'], T['new_uniq'] * 1.0 / max(T['old_q'], 1)))
s = max(T['new_uniq'], 1)
print('新题质量：clean %d (%.0f%%) / warn %d (%.0f%%) / block %d (%.0f%%)' % (
    T['new_clean'], T['new_clean'] * 100.0 / s, T['new_warn'], T['new_warn'] * 100.0 / s,
    T['new_block'], T['new_block'] * 100.0 / s))
print('新题含答案 %d (%.0f%%)' % (T['new_ans'], T['new_ans'] * 100.0 / s))
print('入库预计可抽 %d（clean+部分 warn ≈ %d），对比库内可抽 %d' % (
    T['new_clean'], T['new_clean'], T['old_ok']))

p = r'E:\jin\netclass\data\export\回切_68卷质量评估_20261213.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'name', '库题数', '库可抽', '新题数', '新去重题', 'clean', 'warn', 'block', '含答案'])
    w.writerows(rows)
print('明细:', p)
print('\n最差 6 卷（block 占比高）:')
for x in sorted(rows, key=lambda x: -(x[8] * 1.0 / max(x[5], 1)))[:6]:
    print('  rid=%s %s 库%s(可抽%s) → 新去重%s clean%s warn%s block%s' % (x[0], x[1][:24], x[2], x[3], x[5], x[6], x[7], x[8]))
