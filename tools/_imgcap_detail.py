# -*- coding: utf-8 -*-
"""图数 >100 被挡的题：逐条看清是什么"""
import sys, os, sqlite3, re
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=120)
con.row_factory = sqlite3.Row

rows = con.execute("""SELECT q.id, q.resource_id, q.qtype, q.stem, q.answer, q.has_answer,
                             r.subject, r.grade, r.stage, r.name, r.category, r.question_count
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE (length(q.stem)-length(replace(q.stem,'【IMG:','')))/6
                          + (length(q.stem)-length(replace(q.stem,'【FIG:','')))/6 > 100
                      ORDER BY q.resource_id, q.seq""").fetchall()
print("被图数闸挡住的题:", len(rows))

from collections import Counter
print("学科:", Counter(r['subject'] for r in rows).most_common())
print("题型:", Counter(r['qtype'] for r in rows).most_common())
print("有答案:", Counter(r['has_answer'] for r in rows).most_common())
print("涉及卷:", len(set(r['resource_id'] for r in rows)))
print("卷类目:", Counter(r['category'] for r in rows).most_common())
print("每卷题数:", Counter(r['resource_id'] for r in rows).most_common(8))
print()
seen = set()
for r in rows:
    st = (r['stem'] or '').replace('\n', ' ')
    n = len(re.findall(r'【IMG:|【FIG:', st))
    if r['resource_id'] in seen:
        continue
    seen.add(r['resource_id'])
    print('[%d 图] 卷%d（%d 题/卷）%s %s %s | %s' % (
        n, r['resource_id'], r['question_count'] or 0, r['subject'], r['grade'], r['qtype'], (r['name'] or '')[:52]))
    print('    题干 %d 字: %s' % (len(st), st[:100]))
    print('    …尾: %s' % st[-100:])
    print('    答案:', ((r['answer'] or '')[:60].replace('\n', ' ') or '（无）'))
