import sqlite3, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select id,name,category,coalesce(question_count,0),coalesce(answer_count,0),parse_status
 from resources where is_calc=1 and coalesce(internal_only,0)=1 order by coalesce(question_count,0) desc""").fetchall()
from collections import Counter
print('category', Counter(r[2] for r in rows))
KEEP=re.compile(r'教师版|答案|解析|讲义|第\s*\d+\s*讲|口诀|必背|秘籍|奥数|暑假作业|竞赛|集训')
rel=[r for r in rows if not KEEP.search(r[1])]
keep=[r for r in rows if KEEP.search(r[1])]
print('建议放开', len(rel), '题', sum(r[3] for r in rel), '答案', sum(r[4] for r in rel))
print('建议保持内部', len(keep), '题', sum(r[3] for r in keep))
for r in rel[:15]: print(' OPEN', r[0], r[2], r[3], r[4], '|', r[1][:50])
