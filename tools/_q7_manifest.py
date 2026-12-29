# -*- coding: utf-8 -*-
"""删除前留痕：导出 初中\七年级\数学 下全部卷与题，供核对/回滚"""
import sqlite3, os, csv
ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export')
PAT = r"%初中\七年级\数学%"
c = sqlite3.connect(DB)

n_r = c.execute("select count(*) from resources where path like ?", (PAT,)).fetchone()[0]
n_q = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where r.path like ?", (PAT,)).fetchone()[0]
print('卷 %d / 题 %d' % (n_r, n_q))

with open(os.path.join(OUT, 'Q7_删除前_卷名册_20261210.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['id', 'name', 'path', 'ext', 'parse_status', 'question_count', 'answer_count', 'quality', 'stage', 'grade', 'book_term', 'edition'])
    for r in c.execute("select id,name,path,ext,parse_status,question_count,answer_count,quality,stage,grade,book_term,edition from resources where path like ? order by id", (PAT,)):
        w.writerow(r)

with open(os.path.join(OUT, 'Q7_删除前_题名册_20261210.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['qid', 'rid', 'seq', 'qtype', 'stem80', 'answer40', 'has_answer', 'nopt'])
    for r in c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.has_answer,
                                 length(q.options) from questions q join resources r on r.id=q.resource_id
                          where r.path like ? order by q.resource_id,q.seq""", (PAT,)):
        w.writerow([r[0], r[1], r[2], r[3], (r[4] or '').replace('\n', ' ')[:80],
                    (r[5] or '').replace('\n', ' ')[:40], r[6], r[7] or 0])
print('名册 -> data\\export\\Q7_删除前_卷名册_20261210.csv / Q7_删除前_题名册_20261210.csv')

# 顺带记录全库当前总数，便于删后核对
print('全库题数 %d，卷数 %d' % (
    c.execute("select count(*) from questions").fetchone()[0],
    c.execute("select count(*) from resources").fetchone()[0]))
