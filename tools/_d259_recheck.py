# -*- coding: utf-8 -*-
"""复查 99 卷：排除「占位符题干」后重算相邻重复，假阳性卷还原"""
import sqlite3, sys, json, csv, os
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
BAK = r'E:\jin\netclass\data\backup\D259_99卷出池_20261208_205534.json'
APPLY = '--apply' in sys.argv
PLACE = ('（题干缺失，仅存答案与解析）',)

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
with open(BAK, encoding='utf-8') as f:
    bak = json.load(f)
print('备份含 %d 卷' % len(bak['vols']))

res = []
for v in bak['vols']:
    rid = v['rid']
    qs = [dict(x) for x in con.execute(
        'SELECT seq, stem FROM questions WHERE resource_id=? ORDER BY seq', (rid,))]
    real = [q for q in qs if (q['stem'] or '').strip() not in PLACE and (q['stem'] or '').strip()]
    adj_raw = adj_real = 0
    prev = prev2 = None
    for q in qs:
        s = (q['stem'] or '').strip()
        if prev is not None and s == prev:
            adj_raw += 1
        prev = s
    prev = None
    for q in real:
        s = (q['stem'] or '').strip()
        if prev is not None and s == prev:
            adj_real += 1
        prev = s
    rate_real = adj_real * 100.0 / max(1, len(real))
    res.append(dict(rid=rid, name=v['name'][:40], n_raw=len(qs), n_real=len(real),
                    adj_raw=adj_raw, adj_real=adj_real, rate_real=round(rate_real, 1)))

bad = [x for x in res if x['rate_real'] >= 10]
fake = [x for x in res if x['rate_real'] < 10]
print('\n排除占位题干后：')
print('  真错位（相邻重复率>=10%%）: %d 卷' % len(bad))
print('  假阳性（<10%%）: %d 卷' % len(fake))
print('\n真错位样例:')
for x in sorted(bad, key=lambda y: -y['rate_real'])[:12]:
    print('  %-7s 题%3d 有效%3d 相邻%3d(%.0f%%) %s' % (
        x['rid'], x['n_raw'], x['n_real'], x['adj_real'], x['rate_real'], x['name']))
print('\n假阳性里占位题干占比最高的样例:')
for x in sorted(fake, key=lambda y: -(y['adj_raw'] - y['adj_real']))[:8]:
    print('  %-7s 题%3d 有效%3d 相邻原%3d 有效后%3d(%.0f%%) %s' % (
        x['rid'], x['n_raw'], x['n_real'], x['adj_raw'], x['adj_real'], x['rate_real'], x['name']))

if APPLY:
    qmap = {v['rid']: v['questions'] for v in bak['vols']}
    n_restored = 0
    for v in bak['vols']:
        if v['rid'] in {x['rid'] for x in bad}:
            continue
        for q in v['questions']:
            con.execute('UPDATE questions SET pickable=?, txt_bad=?, txt_reason=? WHERE id=?',
                        (q['pickable'], q['txt_bad'], q['txt_reason'], q['id']))
        con.execute("DELETE FROM quality_flags WHERE flag='align_bad_%d'" % v['rid'])
        n_restored += 1
    con.commit()
    print('\n已还原 %d 卷（真错位 %d 卷保留出池）' % (n_restored, len(bad)))
    print('池内现在 %d' % con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
    # 占位题干一律出池（题干缺失不可能被抽中）
    cur = con.execute("UPDATE questions SET pickable=0 WHERE trim(stem)='（题干缺失，仅存答案与解析）' AND pickable=1")
    con.commit()
    print('占位题干在池内被置 0: %d 条' % cur.rowcount)
else:
    print('\n（dry run，加 --apply 还原）')
