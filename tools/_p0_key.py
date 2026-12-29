# -*- coding: utf-8 -*-
u"""P0 分类：无答案卷里，卷名带「答案/解析」的（答案在卷内但没抽出来）有多少"""
import sqlite3, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT r.id rid, r.name, r.subject, r.stage,
                           count(q.id) noans
                    FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE q.pickable=1 AND q.has_answer=0
                    GROUP BY r.id""").fetchall()
print(u'无答案卷 %d 张，合计 %d 题' % (len(rows), sum(r['noans'] for r in rows)))
key = [r for r in rows if (u'答案' in (r['name'] or u'')) or (u'解析' in (r['name'] or u''))]
print(u'卷名带「答案/解析」的 %d 卷 / %d 题' % (len(key), sum(r['noans'] for r in key)))
print(u'其余 %d 卷 / %d 题' % (len(rows) - len(key), sum(r['noans'] for r in rows) - sum(r['noans'] for r in key)))
print(u'\n带答案卷名前 10：')
for r in sorted(key, key=lambda x: -x['noans'])[:10]:
    print(u'  rid=%-7s %4d题 %s | %s' % (r['rid'], r['noans'], (r['name'] or '')[:46], r['subject']))
print(u'\n无答案卷名前 10：')
rest = [r for r in rows if r not in key]
for r in sorted(rest, key=lambda x: -x['noans'])[:10]:
    print(u'  rid=%-7s %4d题 %s | %s' % (r['rid'], r['noans'], (r['name'] or '')[:46], r['subject']))
