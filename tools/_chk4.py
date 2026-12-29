import sqlite3, json, re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
print("=== D206 选项疑似丢符号 ===")
n=0
for r in c.execute("select q.id,q.resource_id,r.subject,q.options from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject in ('数学','物理') limit 400000"):
    try: ol=[str(x) for x in json.loads(r['options'] or '[]')]
    except: continue
    if any(re.search(r'(?<![A-Za-z])[a-z]\d(?![\d.])',x) and not re.search(r'[a-z]\d[a-z]',x) and len(x)<=20 for x in ol):
        print(" #%d %s %s" % (r['id'], r['subject'], str(ol)[:100])); n+=1
        if n>=4: break
print("\n=== D305 答案抄题干 ===")
n=0
for r in c.execute("select id,resource_id,stem,answer from questions where pickable=1 and length(answer)>=10 limit 400000"):
    s=re.sub(r'\s+','',r['stem'] or ''); a=(r['answer'] or '').strip()
    if len(s)>=10 and a[:10]==s[:10]:
        print(" #%d 题干:%s" % (r['id'], s[:30])); print("      答案:%s" % a[:50]); n+=1
        if n>=3: break
print("\n=== D515 一题7张以上图 ===")
n=0
for r in c.execute("select id,resource_id,stem from questions where pickable=1 limit 400000"):
    k=len(re.findall(r'【(?:IMG|FIG):[^】]+】', r['stem'] or ''))
    if k>=7:
        print(" #%d 图%d张 %s" % (r['id'], k, (r['stem'] or '').replace('\n',' ')[:70])); n+=1
        if n>=3: break
