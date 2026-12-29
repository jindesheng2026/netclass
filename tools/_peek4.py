import sqlite3, collections
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory=sqlite3.Row
rows = list(c.execute("select q.stem,q.options,q.analysis, q.difficulty from questions q join resources r on r.id=q.resource_id where r.grade='七年级' and r.subject='数学' and q.has_answer=1 and coalesce(r.internal_only,0)=0"))
print('池', len(rows))
def hit(kws, field='stem'):
    n = 0
    for r in rows:
        s = (r['stem'] or '') + (r['options'] or if_opt) if field=='both' else (r['stem'] or '') + (r['options'] or '')
        if any(k in s for k in kws): n += 1
    return n
if_opt = ''
sets = {
 '整式乘除(现)': ['同底数幂','幂的乘方','积的乘方','整式的乘法','平方差公式','完全平方公式','整式的除法'],
 '整式乘除(扩)': ['同底数幂','幂的乘方','积的乘方','整式的乘法','平方差公式','完全平方公式','整式的除法','单项式乘','多项式乘','乘法公式','科学记数法×'],
}
for k,v in sets.items():
    print(k, 'stem命中', hit(v), '| 加入解析命中', sum(1 for r in rows if any(w in ((r['stem'] or '')+(r['analysis'] or '')) for w in v)), '| 加选项+解析', sum(1 for r in rows if any(w in ((r['stem'] or '')+(r['options'] or '')+(r['analysis'] or '')) for w in v)))
