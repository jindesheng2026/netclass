# -*- coding: utf-8 -*-
u"""无答案题的题型/卷数结构：判断 35 万缺口里真正的硬缺口有多大"""
import sqlite3, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row

print(u'无答案（在池）按题型：')
for r in c.execute("SELECT qtype,count(*) n FROM questions WHERE pickable=1 AND has_answer=0 GROUP BY qtype ORDER BY n DESC"):
    print(u'  %-8s %6d' % (r['qtype'], r['n']))

print(u'\n各题型「有答案率」：')
for r in c.execute("""SELECT qtype,
        SUM(CASE WHEN has_answer=1 THEN 1 ELSE 0 END) ok,
        SUM(CASE WHEN has_answer=0 THEN 1 ELSE 0 END) no
        FROM questions WHERE pickable=1 GROUP BY qtype"""):
    tot = r['ok'] + r['no']
    print(u'  %-8s 有答案 %6d / %6d  = %.0f%%' % (r['qtype'], r['ok'], tot, 100.0 * r['ok'] / max(tot, 1)))

print(u'\n无答案题涉及卷数：')
n = c.execute("SELECT count(DISTINCT resource_id) FROM questions WHERE pickable=1 AND has_answer=0").fetchone()[0]
print(u'  %d 卷' % n)
rows = c.execute("""SELECT resource_id, count(*) n FROM questions WHERE pickable=1 AND has_answer=0
                    GROUP BY resource_id ORDER BY n DESC LIMIT 12""").fetchall()
print(u'  单卷无答案最多：')
for r in rows:
    nm = c.execute('SELECT name FROM resources WHERE id=?', (r['resource_id'],)).fetchone()
    print(u'    rid=%-7s %4d 题  %s' % (r['resource_id'], r['n'], (nm[0] if nm else '')[:52]))

print(u'\n试卷本身标记（is_answer_key / src_noans）：')
for r in c.execute("""SELECT r.is_answer_key, r.src_noans, count(DISTINCT r.id) papers, count(q.id) qs
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1 AND q.has_answer=0 GROUP BY r.is_answer_key, r.src_noans"""):
    print(u'  is_answer_key=%s src_noans=%s → %d 卷 / %d 题' % (r['is_answer_key'], r['src_noans'], r['papers'], r['qs']))
