# -*- coding: utf-8 -*-
"""放开计算训练里「学生可用」类资料的 internal_only（教师版/讲义/奥数等仍保持内部）
用法: python tools\open_calc_internal.py [--run]
判定：is_calc=1 且 internal_only=1，名称不含 教师版/答案/解析/讲义/第N讲/口诀/必背/秘籍/奥数/暑假作业/竞赛/集训
"""
import sqlite3, re, sys
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
KEEP = re.compile(r'教师版|答案|解析|讲义|第\s*\d+\s*讲|口诀|必背|秘籍|奥数|暑假作业|竞赛|集训')

c = sqlite3.connect(DB, timeout=120)
c.text_factory = str
cur = c.cursor()
rows = cur.execute("""select id,name,category,coalesce(question_count,0),coalesce(answer_count,0)
    from resources where is_calc=1 and coalesce(internal_only,0)=1 order by 4 desc""").fetchall()
rel = [r for r in rows if not KEEP.search(r[1])]
keep = [r for r in rows if KEEP.search(r[1])]
print('计算训练 internal_only=1 共 %d 卷' % len(rows))
print('  放开（学生可用）%d 卷 / %d 题 / %d 答案' % (len(rel), sum(r[3] for r in rel), sum(r[4] for r in rel)))
print('  保持内部 %d 卷 / %d 题' % (len(keep), sum(r[3] for r in keep)))
from collections import Counter
print('  放开部分 category', Counter(r[2] for r in rel))
print('  注意：category=教辅 的卷即使放开 internal_only，仍会被 build_pickable 的教辅压回挡住')
if RUN:
    n = 0
    for rid, name, cat, qn, an in rel:
        cur.execute('update resources set internal_only=0 where id=?', (rid,))
        n += 1
    c.commit()
    print('已放开', n, '卷')
