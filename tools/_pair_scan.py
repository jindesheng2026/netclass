# -*- coding: utf-8 -*-
"""四科剩余无答案卷：能否从同目录教师版/解析版配对补答案（只统计，不写库）"""
import sqlite3, sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db, answer_fill

rows = db.qall("""SELECT id,name,subject,question_count FROM resources
   WHERE parse_status IN ('parsed','noanswer') AND COALESCE(answer_count,0)=0
     AND COALESCE(question_count,0)>0 AND dup_of IS NULL
     AND subject IN ('英语','语文','生物','地理')
   ORDER BY subject, id""")
print("四科仍无答案卷:", len(rows))
import collections
by = collections.Counter()
hit = []
for r in rows:
    try:
        p = answer_fill.strict_find_pair(r['id'])
    except Exception:
        p = None
    by[r['subject']] += 1
    if p:
        hit.append((r['subject'], r['id'], p['id'], p['answer_count'], r['name'][:36], p['name'][:30]))
print("有严格配对可抄的卷:", len(hit))
for h in hit[:10]:
    print("  %s 卷%s ← 源卷%s（%d 答案） %s || %s" % h)
print("按科目有配对:", collections.Counter(h[0] for h in hit))
