# -*- coding: utf-8 -*-
import sqlite3, os
DB = r'E:\jin\netclass\data\app.db'
PAT = r"%初中\七年级\数学%"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
print('--- exams 引用 ---')
for r in c.execute("select * from exams where resource_id in (select id from resources where path like ?)", (PAT,)):
    d = dict(r); print({k: (str(v)[:40] if v is not None else None) for k, v in d.items()})
print('--- answers 引用 ---')
for r in c.execute("""select a.* from answers a where a.question_id in
                      (select q.id from questions q join resources r on r.id=q.resource_id where r.path like ?)""", (PAT,)):
    print(dict(r))
print('--- 表结构速查 ---')
for t in ('question_fp', 'quality_flags', 'pool_block', 'copyright_tier', 'manual_block', 'questions_bak_opts', 'question_clean_archive', '_pick_bak', '_diff_bak', 'questions_qc_bak_20261205'):
    cols = [r[1] for r in c.execute('pragma table_info("%s")' % t)]
    n = c.execute('select count(*) from "%s"' % t).fetchone()[0]
    print('  %-26s %8d  %s' % (t, n, ','.join(cols[:8])))
