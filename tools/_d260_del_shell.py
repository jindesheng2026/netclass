# -*- coding: utf-8 -*-
"""D260：清 3,716 条空壳占位题（先查引用、再备份、再删）"""
import sqlite3, sys, json, os, time
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

SHELL = "stem LIKE '（题干缺失%' AND trim(coalesce(answer,''))='' AND trim(coalesce(analysis,''))=''"
ids = [r[0] for r in con.execute('SELECT id FROM questions WHERE ' + SHELL)]
print('空壳条数: %d' % len(ids))

# 1) 找出所有含 qid 相关列的表，检查引用
print('\n=== 引用检查 ===')
tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
ref_total = {}
for t in tables:
    cols = [c[1] for c in con.execute('PRAGMA table_info(%s)' % t)]
    qcols = [c for c in cols if c in ('qid', 'question_id', 'q_id')]
    if not qcols:
        continue
    for c in qcols:
        try:
            n = con.execute('SELECT COUNT(*) FROM %s WHERE %s IN (SELECT id FROM questions WHERE %s)'
                            % (t, c, SHELL)).fetchone()[0]
        except Exception as e:
            n = -1
            print('  查 %s.%s 失败: %s' % (t, c, e))
        ref_total[(t, c)] = n
        print('  %-18s.%-10s 引用 %d 行' % (t, c, n))

# 2) 备份
rows = [dict(x) for x in con.execute(
    'SELECT id,resource_id,seq,stem,answer,analysis,pickable,has_answer FROM questions WHERE ' + SHELL)]
fn = r'E:\jin\netclass\data\backup\D260_空壳3716_%s.json' % time.strftime('%Y%m%d_%H%M%S')
os.makedirs(os.path.dirname(fn), exist_ok=True)
json.dump(rows, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
print('\n备份 -> %s (%.2f MB)' % (fn, os.path.getsize(fn) / 1e6))

n_before = con.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
if APPLY:
    # 题级 flag 随题一起清（否则留 qid 悬空）
    nf = con.execute("DELETE FROM quality_flags WHERE qid IN (SELECT id FROM questions WHERE %s)" % SHELL).rowcount
    cur = con.execute('DELETE FROM questions WHERE ' + SHELL)
    con.commit()
    n_after = con.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    print('已删除 %d 条；总数 %d -> %d' % (cur.rowcount, n_before, n_after))
    print('剩余占位题干: %d（应为 318）' % con.execute(
        "SELECT COUNT(*) FROM questions WHERE stem LIKE '（题干缺失%'").fetchone()[0])
    print('池内: %d' % con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
else:
    print('\n（dry run，加 --apply 删除）')
