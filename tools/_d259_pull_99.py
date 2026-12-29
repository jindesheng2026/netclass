# -*- coding: utf-8 -*-
"""D259 批量：99 卷整卷重号错位 → 出池（逐卷可回滚）"""
import sqlite3, sys, csv, json, os, time
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
SRC = r'E:\jin\netclass\data\export\D259_疑似整卷错位卷.csv'
APPLY = '--apply' in sys.argv

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

vols = []
with open(SRC, encoding='utf-8-sig') as f:
    for x in csv.DictReader(f):
        vols.append((int(x['rid']), x['name'], int(x['n_q']), float(x['adj_rate'])))
print('待处置卷 %d，题数合计 %d' % (len(vols), sum(v[2] for v in vols)))

# 备份：仅存会被改的字段
bak = {'ts': time.strftime('%Y%m%d_%H%M%S'), 'vols': []}
touched = 0
for rid, name, nq, ar in vols:
    qs = [dict(x) for x in con.execute(
        'SELECT id, seq, pickable, txt_bad, txt_reason FROM questions WHERE resource_id=?', (rid,))]
    bak['vols'].append({'rid': rid, 'name': name, 'adj_rate': ar, 'questions': qs})
    touched += sum(1 for q in qs if q['pickable'] == 1 or q['txt_bad'] == 0)

dir_bak = r'E:\jin\netclass\data\backup'
os.makedirs(dir_bak, exist_ok=True)
fn = os.path.join(dir_bak, 'D259_99卷出池_%s.json' % bak['ts'])
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(bak, f, ensure_ascii=False)
print('备份 -> %s (%.1f MB)' % (fn, os.path.getsize(fn) / 1e6))

pool_before = con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
if not APPLY:
    print('（dry run）预计改动 %d 条，池内 %d -> 约 %d' % (touched, pool_before, pool_before - touched))
    sys.exit(0)

now = time.strftime('%Y-%m-%d %H:%M:%S')
for rid, name, nq, ar in vols:
    con.execute("UPDATE questions SET pickable=0, txt_bad=1, txt_reason='整卷重号·题干切碎' "
                "WHERE resource_id=?", (rid,))
    con.execute("INSERT OR REPLACE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
                "VALUES(0,?,'align_bad',3,?,?,'D259',1)",
                (rid, '相邻重复率%.0f%%，题号与原卷错位' % ar, now))
con.commit()

pool_after = con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
print('已处理 %d 卷；池内 %d -> %d（减少 %d，%.2f%%）' % (
    len(vols), pool_before, pool_after, pool_before - pool_after,
    (pool_before - pool_after) * 100.0 / pool_before))
print('这些卷池内剩余题:', con.execute(
    'SELECT COUNT(*) FROM questions WHERE pickable=1 AND resource_id IN (%s)'
    % ','.join(str(v[0]) for v in vols)).fetchone()[0])
