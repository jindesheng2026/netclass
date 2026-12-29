# -*- coding: utf-8 -*-
"""failed 卷里的旧题扫描：957 道都是什么货色，能不能删"""
import sqlite3, sys, csv, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row

rows = c.execute("""SELECT q.id qid, q.resource_id rid, q.seq, q.qtype, q.has_answer, q.pickable,
       length(q.stem) L, substr(replace(q.stem,char(10),' '),1,60) s,
       r.name, r.subject, r.parse_status, r.question_count, r.answer_count
     FROM resources r JOIN questions q ON q.resource_id=r.id
     WHERE r.parse_status='failed'""").fetchall()
print("题数:", len(rows), " 卷数:", len({r['rid'] for r in rows}))
print("有答案:", sum(1 for r in rows if r['has_answer']))
print("pickable=1:", sum(1 for r in rows if r['pickable']))
print("pickable=1 且有答案:", sum(1 for r in rows if r['pickable'] and r['has_answer']))
print("题干长度: min %d / 中位 %d / max %d" % (
    min(r['L'] for r in rows), sorted(r['L'] for r in rows)[len(rows) // 2], max(r['L'] for r in rows)))
print()
per = collections.Counter()
for r in rows:
    per[(r['rid'], r['name'][:34], r['subject'])] += 1
print("按卷（题数降序，前 12）:")
for (rid, name, subj), n in per.most_common(12):
    a = sum(1 for r in rows if r['rid'] == rid and r['has_answer'])
    p = sum(1 for r in rows if r['rid'] == rid and r['pickable'])
    print("  卷%-7s %-4s 题%-3d 有答案%-3d 可抽%-3d %s" % (rid, subj, n, a, p, name))
print()
print("抽样 5 条:")
for r in rows[:5]:
    print("  #%s 卷%s %s 长%d 答%s 可抽%s | %s" % (r['qid'], r['rid'], r['qtype'], r['L'], r['has_answer'], r['pickable'], r['s']))
