# -*- coding: utf-8 -*-
"""D260：占位题干卷的题数按「有效题干」重算（不删任何题）"""
import sqlite3, sys, json, os, time
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

rids = [r['rid'] for r in con.execute(
    "SELECT DISTINCT resource_id rid FROM questions WHERE stem LIKE '（题干缺失%'")]
print('涉及卷 %d' % len(rids))

rows = []
for rid in rids:
    n_all, n_real, n_ans = con.execute("""
        SELECT COUNT(*),
               SUM(CASE WHEN stem LIKE '（题干缺失%' THEN 0 ELSE 1 END),
               SUM(CASE WHEN stem LIKE '（题干缺失%' THEN 0 ELSE (CASE WHEN trim(coalesce(answer,''))<>'' THEN 1 ELSE 0 END) END)
        FROM questions WHERE resource_id=?""", (rid,)).fetchone()
    r = con.execute('SELECT question_count, answer_count, name FROM resources WHERE id=?', (rid,)).fetchone()
    rows.append((rid, r['name'], r['question_count'], n_real, r['answer_count'], n_ans))

delta = sum((x[3] - (x[2] or 0)) for x in rows)
print('题数合计: 原 %d -> 有效 %d（净减 %d）' % (sum(x[2] or 0 for x in rows), sum(x[3] for x in rows), -delta))
print('\n差异最大的 10 卷:')
for x in sorted(rows, key=lambda y: (y[3] - (y[2] or 0)))[:10]:
    print('  %-7s %4d -> %4d  %s' % (x[0], x[2] or 0, x[3], x[1][:40]))

if APPLY:
    bak = {str(x[0]): {'question_count': x[2], 'answer_count': x[4]} for x in rows}
    fn = r'E:\jin\netclass\data\backup\D260_占位卷题数_%s.json' % time.strftime('%Y%m%d_%H%M%S')
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    json.dump(bak, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
    for rid, name, qc, n_real, ac, n_ans in rows:
        con.execute('UPDATE resources SET question_count=?, answer_count=? WHERE id=?', (n_real, n_ans, rid))
    con.commit()
    print('\n已更新 %d 卷；备份 -> %s' % (len(rows), fn))
else:
    print('\n（dry run，加 --apply 写入）')
