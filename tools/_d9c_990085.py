# -*- coding: utf-8 -*-
"""查 #990085 等选择题选项丢失"""
import os, sys, json, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
con.row_factory = sqlite3.Row
cur = con.cursor()
IDS = [990085, 990088, 990090, 990093]
for qid in IDS:
    r = cur.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not r:
        print('#%d 不存在' % qid); continue
    d = dict(r)
    imgs = json.loads(d['images'] or '[]')
    print('=' * 70)
    print('#%d rid=%s seq=%s qtype=%s stem=%d字 opts=%r answer=%r analysis=%d字' % (
        qid, d['resource_id'], d['seq'], d['qtype'], len(d['stem'] or ''), d['options'], d['answer'], len(d['analysis'] or '')))
    print('  has_answer=%s opts_bad=%s pickable=%s txt_bad=%s imgs=%d score=%s' % (
        d['has_answer'], d['opts_bad'], d['pickable'], d['txt_bad'], len(imgs), d['score']))
    print('  STEM:', (d['stem'] or '')[:300].replace('\n', ' | '))
    if imgs: print('  IMG:', imgs[:6], '...' if len(imgs) > 6 else '')
rid = dict(cur.execute("SELECT resource_id FROM questions WHERE id=990085").fetchone())['resource_id']
print('\n卷 %s 全部题：' % rid)
for r in cur.execute("SELECT id, seq, qtype, length(stem), options, has_answer, opts_bad, pickable FROM questions WHERE resource_id=? ORDER BY seq", (rid,)):
    print('  seq=%-4s #%-8s %-6s stem=%-5s opts=%-60r ans=%s bad=%s pick=%s' % (r[1], r[0], r[2], r[3], (r[4] or '')[:58], r[5], r[6], r[7]))
res = cur.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
if res:
    d = dict(res); print('\n资源:', {k: d[k] for k in ('id', 'name', 'subject', 'grade', 'question_count', 'answer_count', 'quality', 'internal_only') if k in d})
con.close()
