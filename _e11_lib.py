# -*- coding: utf-8 -*-
"""全库按 ans_guard 同一判据复核（D405）
dry：统计命中数 + 抽样
apply：清空命中答案（has_answer=0、txt_reason 留痕），逐卷 _ag<rid>_bak 备份
"""
import json
import sys

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import db
import ans_guard

APPLY = '--apply' in sys.argv
LIMIT = 0
for i, a in enumerate(sys.argv):
    if a == '--limit':
        LIMIT = int(sys.argv[i + 1])

SQL = ("SELECT q.id,q.resource_id,q.seq,q.src_seq,q.qtype,q.stem,q.answer,q.analysis "
       "FROM questions q WHERE q.answer IS NOT NULL AND q.answer<>''")

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute(SQL).fetchall()
print('扫描分母：有答案题 %d 条' % len(rows))

hit = []
for r in rows:
    q = {'qtype': r['qtype'], 'stem': r['stem'], 'answer': r['answer'],
         'seq': r['seq'], '_num': r['src_seq']}
    why = ans_guard.judge(q)
    if why:
        hit.append({'id': r['id'], 'rid': r['resource_id'], 'seq': r['seq'],
                    'qtype': r['qtype'], 'answer': r['answer'], 'why': why,
                    'stem': (r['stem'] or '')[:90]})
print('命中 %d 条，涉及 %d 卷' % (len(hit), len({h['rid'] for h in hit})))
for h in hit[:12]:
    print('  #%-8d 卷%-7d [%-6s] %-18s | %s' % (
        h['id'], h['rid'], h['qtype'], repr(h['answer'])[:18], h['stem'][:46]))
out = 'data\\export\\答案错配_守卫复核_20261215.json'
json.dump(hit, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('明细：' + out)
if not APPLY:
    print('（干跑，未改库）')
    sys.exit(0)

touched, skipped = [], 0
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    by_rid = {}
    for h in hit:
        by_rid.setdefault(h['rid'], []).append(h)
    for rid, items in by_rid.items():
        bak = '_ag%d_bak' % rid
        c.execute('DROP TABLE IF EXISTS %s' % bak)
        c.execute('CREATE TABLE %s AS SELECT id,answer,has_answer,txt_reason FROM questions WHERE resource_id=?'
                  % bak, (rid,))
        n = 0
        for h in items:
            cur = c.execute('SELECT answer FROM questions WHERE id=?', (h['id'],)).fetchone()
            if not cur or (cur['answer'] or '') != (h['answer'] or ''):
                skipped += 1
                continue
            c.execute('UPDATE questions SET answer=\'\', has_answer=0, txt_reason=? WHERE id=?',
                      ('答案疑错配（%s），原值 %s，待补' % (h['why'], (h['answer'] or '')[:40]), h['id']))
            n += 1
        if n:
            touched.append({'rid': rid, 'n': n, 'bak': bak})
            # 卷级答案数跟着改
            c.execute('UPDATE resources SET answer_count=(SELECT count(*) FROM questions '
                      'WHERE resource_id=? AND has_answer=1) WHERE id=?', (rid, rid))
    c.commit()
print('落库 %d 条，跳过 %d 条，涉及 %d 卷' % (sum(t['n'] for t in touched), skipped, len(touched)))
json.dump({'applied': sum(t['n'] for t in touched), 'skipped': skipped,
           'vols': touched}, open('data\\export\\答案错配_守卫处置台账_20261215.json', 'w',
                                 encoding='utf-8'), ensure_ascii=False, indent=1)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('库内有答案题：%d' % c.execute('SELECT count(*) FROM questions WHERE has_answer=1').fetchone()[0])
