# -*- coding: utf-8 -*-
"""删除 初中\七年级\数学 下的卷与题，并清理指向它们的索引（备份表保留）

dry:  python tools/_q7_del.py
run:  python tools/_q7_del.py --run
"""
import sqlite3, os, json, sys
ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
PAT = r"%初中\七年级\数学%"
RUN = '--run' in sys.argv
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

SUB_R = "select id from resources where path like ?"
SUB_Q = "select id from questions where resource_id in (select id from resources where path like ?)"
rids = [r[0] for r in c.execute(SUB_R, (PAT,))]
nq = c.execute("select count(*) from (%s)" % SUB_Q, (PAT,)).fetchone()[0]
print('待删 卷 %d / 题 %d' % (len(rids), nq))

JOBS = [
    ('answers(空作答)', "delete from answers where coalesce(user_answer,'')='' and question_id in (%s)" % SUB_Q, 1),
    ('question_fp', "delete from question_fp where qid in (%s)" % SUB_Q, 1),
    ('quality_flags.qid', "delete from quality_flags where qid in (%s)" % SUB_Q, 1),
    ('manual_block', "delete from manual_block where qid in (%s)" % SUB_Q, 1),
    ('questions', "delete from questions where resource_id in (%s)" % SUB_R, 1),
    ('exams(过期未答)', "delete from exams where status='expired' and resource_id in (%s)" % SUB_R, 1),
    ('resources', "delete from resources where path like ?", 1),
    ('quality_flags.rid', "delete from quality_flags where rid in (%s)" % SUB_R, 1),
    ('pool_block', "delete from pool_block where rid in (%s)" % SUB_R, 1),
    ('copyright_tier', "delete from copyright_tier where resource_id in (%s)" % SUB_R, 1),
]
KEEP = ['questions_bak_opts', 'questions_qc_bak_20261205', 'question_clean_archive', '_pick_bak', '_diff_bak']

if not RUN:
    print('dry-run，未改动；将清理的表:', [j[0] for j in JOBS])
    print('保留:', KEEP)
    sys.exit(0)

json.dump(rids, open(os.path.join(ROOT, 'data', 'export', 'Q7_删除rid_20261210.json'), 'w'), ensure_ascii=False)
for name, sql, _ in JOBS:
    if sql.endswith('path like ?'):
        n = c.execute(sql, (PAT,)).rowcount
    else:
        n = c.execute(sql, (PAT,)).rowcount
    print('  %-18s %d' % (name, n))
    c.commit()

print('全库剩余：题 %d / 卷 %d' % (
    c.execute('select count(*) from questions').fetchone()[0],
    c.execute('select count(*) from resources').fetchone()[0]))
print('保留的备份表:', KEEP)
