import sqlite3, json, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
base="""FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE r.subject='数学' AND r.grade LIKE '%年级' AND q.has_answer=1
          AND r.dup_of IS NULL AND COALESCE(r.internal_only,0)=0"""
print('初中数学可用题:', c.execute('SELECT COUNT(*) '+base).fetchone()[0])
rows=c.execute("SELECT q.id,q.qtype,q.stem,q.options "+base+" AND q.qtype IN ('multi','choice')").fetchall()
print('选择题池:', len(rows))
big=[]; mark=[]
for i,qt,st,op in rows:
    try: ol=json.loads(op or '[]')
    except Exception: continue
    if not ol: continue
    mx=max(len(str(x)) for x in ol)
    if mx>80: big.append((i,mx,len(ol)))
    t=' '.join(str(x) for x in ol)
    if len(re.findall(r'[①②③④]', t))>=2 or (('（1）' in t or '(1)' in t) and ('（2）' in t or '(2)' in t)):
        mark.append(i)
print('选项单项>80字:', len(big), ' 例:', big[:5])
print('选项里含≥2个小问标记:', len(mark))
# 交叉：既超长又含小问标记
s1={x[0] for x in big}; s2=set(mark)
print('两者都中:', len(s1&s2), '  仅超长:', len(s1-s2), '  仅小问标记:', len(s2-s1))
print()
print('超长选项长度分布:')
import collections
print(collections.Counter(min(x[1]//100*100, 900) for x in big))
