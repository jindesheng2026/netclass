import sqlite3, json, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
base="""FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE r.subject='数学' AND r.grade LIKE '%年级' AND q.has_answer=1
          AND r.dup_of IS NULL AND COALESCE(r.internal_only,0)=0
          AND q.qtype IN ('multi','choice') AND COALESCE(q.opts_bad,0)=0"""
rows=c.execute("SELECT q.id,q.stem,q.options "+base).fetchall()
print('待检查的选择题（未标坏）:', len(rows))
LEAK=re.compile(r'【\s*(?:思路点拨|解题过程|考点|分析|解答|详解|点睛|点评|答案|小问)\s*】')
n_long=n_leak=n_mark=0
only_long=set(); allbad=set()
for i,st,op in rows:
    try: ol=json.loads(op or '[]')
    except Exception: continue
    if len(ol)<3: continue
    mx=max(len(str(x)) for x in ol)
    bad=False
    if mx>80: n_long+=1; bad=True
    if LEAK.search(' '.join(str(x) for x in ol)): n_leak+=1; bad=True
    if any(len(re.findall(r'[①②③④]', str(x)))>=2 and len(str(x))>40 for x in ol): n_mark+=1; bad=True
    if bad: allbad.add(i)
print('单项>80字: %d  选项含解析词: %d  单选项含2+小问标记: %d' % (n_long,n_leak,n_mark))
print('去重后要标坏: %d 道' % len(allbad))
# 顺带看：这题在不在名单
print('990836 在名单内:', 990836 in allbad)
