# -*- coding: utf-8 -*-
"""初中数学「在池无答案」摸底：把 13.5 万道无答案题按「可救/不可救」切开
判据：资源 answer_count>0（原卷里有答案，只是这批题没抓到）→ 可救
      answer_count=0（整卷就没有答案区/是学生版无答案）→ 不可救，应压出池
输出：卷级 CSV + 控制台汇总
"""
import csv
import io
import os
import sqlite3
import time

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export', 'cm3_无答案摸底_%s.csv' % time.strftime('%Y%m%d'))
G = "r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')"

con = sqlite3.connect('file:%s?mode=ro' % DB, uri=True)
con.row_factory = sqlite3.Row
q = lambda s, p=(): con.execute(s, p).fetchone()[0]


def head(t):
    print('\n== %s ==' % t)


total = q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
             WHERE """ + G + " AND q.pickable=1 AND q.has_answer=0")
vols = q("""SELECT COUNT(DISTINCT q.resource_id) FROM questions q JOIN resources r ON r.id=q.resource_id
            WHERE """ + G + " AND q.pickable=1 AND q.has_answer=0")
print(u'初中数学在池无答案：%d 题 / %d 卷' % (total, vols))

head(u'按年级')
for r in con.execute("""SELECT r.grade, COUNT(*) n, COUNT(DISTINCT r.id) v FROM questions q
        JOIN resources r ON r.id=q.resource_id WHERE """ + G + """
        AND q.pickable=1 AND q.has_answer=0 GROUP BY r.grade ORDER BY n DESC"""):
    print(u'  %s: %d 题 / %d 卷' % (r['grade'], r['n'], r['v']))

head(u'按资源类别')
for r in con.execute("""SELECT COALESCE(r.category,'(空)') c, COUNT(*) n, COUNT(DISTINCT r.id) v FROM questions q
        JOIN resources r ON r.id=q.resource_id WHERE """ + G + """
        AND q.pickable=1 AND q.has_answer=0 GROUP BY c ORDER BY n DESC LIMIT 12"""):
    print(u'  %s: %d 题 / %d 卷' % (r['c'], r['n'], r['v']))

head(u'按题型')
for r in con.execute("""SELECT q.qtype, COUNT(*) n FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE """ + G + """ AND q.pickable=1 AND q.has_answer=0 GROUP BY q.qtype ORDER BY n DESC LIMIT 10"""):
    print(u'  %s: %d' % (r['qtype'], r['n']))

head(u'可救 vs 不可救（按资源的 answer_count）')
resc = q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE """ + G + """
           AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0""")
dead = total - resc
print(u'  可救（同卷有答案被解析到）: %d 题 (%.1f%%)' % (resc, 100.0 * resc / max(total, 1)))
print(u'  不可救（整卷没答案区）    : %d 题 (%.1f%%)' % (dead, 100.0 * dead / max(total, 1)))

head(u'题干构成')
img = q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE """ + G + """
         AND q.pickable=1 AND q.has_answer=0 AND q.stem LIKE '%【IMG:%'""")
print(u'  题干含公式图: %d 题 (%.1f%%)' % (img, 100.0 * img / max(total, 1)))
noopt = q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE """ + G + """
           AND q.pickable=1 AND q.has_answer=0 AND q.qtype='choice'
           AND (q.options IS NULL OR TRIM(q.options)='')""")
choice = q("""SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE """ + G + """
            AND q.pickable=1 AND q.has_answer=0 AND q.qtype='choice'""")
print(u'  选择题缺选项: %d / %d' % (noopt, choice))

head(u'写卷级清单')
rows = con.execute("""SELECT r.id, r.name, r.ext, r.grade, COALESCE(r.category,'') cat,
        COALESCE(r.answer_count,0) ac, COUNT(*) n
        FROM questions q JOIN resources r ON r.id=q.resource_id WHERE """ + G + """
        AND q.pickable=1 AND q.has_answer=0
        GROUP BY r.id ORDER BY n DESC""").fetchall()
with io.open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['resource_id', '卷名', '扩展名', '年级', '类别', '该卷已有答案数', '在池无答案题数', '判定'])
    n_resc = n_dead = 0
    for r in rows:
        verdict = u'可救' if r['ac'] > 0 else u'整卷无答案'
        if r['ac'] > 0:
            n_resc += 1
        else:
            n_dead += 1
        w.writerow([r['id'], r['name'], r['ext'], r['grade'], r['cat'], r['ac'], r['n'], verdict])
print(u'  卷数 %d（可救 %d / 整卷无答案 %d）' % (len(rows), n_resc, n_dead))
print(u'  CSV: %s' % OUT)

head(u'样卷（无答案题最多的 10 卷）')
for r in rows[:10]:
    print(u'  %s [%s] ans=%s 无答案=%d %s' % (r['id'], r['cat'] or '-', r['ac'], r['n'], (r['name'] or '')[:34]))