# -*- coding: utf-8 -*-
"""2026-12-02 修：has_answer=1 但 answer 为空的题，has_answer 必须置 0
否则选择/判断/多选会被算进「可自动判分」，学生交卷判不了分。"""
import sqlite3, json, os
ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
c = sqlite3.connect('data/app.db')
rows = c.execute("SELECT id,qtype,resource_id,answer,analysis FROM questions "
                 "WHERE has_answer=1 AND (answer IS NULL OR trim(answer)='')").fetchall()
print('待修 %d 道' % len(rows))
json.dump([{'id': r[0], 'qtype': r[1], 'resource_id': r[2], 'answer': r[3]} for r in rows],
          open('data/_hasans_fix_bak.json', 'w', encoding='utf-8'), ensure_ascii=False)
c.executemany("UPDATE questions SET has_answer=0 WHERE id=?", [(r[0],) for r in rows])
# 同步卷级 answer_count，保持卷内计数与题级一致
rids = sorted({r[2] for r in rows if r[2]})
for rid in rids:
    n = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (rid,)).fetchone()[0]
    c.execute("UPDATE resources SET answer_count=? WHERE id=?", (n, rid))
c.commit()
print('已置 has_answer=0：%d 道，涉及 %d 卷' % (len(rows), len(rids)))
for qt, n in c.execute("SELECT qtype,COUNT(*) FROM questions WHERE has_answer=0 AND answer IS NOT NULL AND trim(answer)<>'' GROUP BY qtype ORDER BY 2 DESC"):
    print('  仍有答案但标无：', qt, n)
auto = "qtype IN ('choice','judge','multi') AND has_answer=1 AND opts_bad=0 AND cond_bad=0"
print('可自动判分题（修后）：', c.execute('SELECT COUNT(*) FROM questions WHERE ' + auto).fetchone()[0])
print('其中 answer 为空仍混入：', c.execute(
    "SELECT COUNT(*) FROM questions WHERE " + auto + " AND (answer IS NULL OR trim(answer)='')").fetchone()[0])
