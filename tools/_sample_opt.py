import sqlite3, json, re, random
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
base="""FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE r.subject='数学' AND r.grade LIKE '%年级' AND q.has_answer=1
          AND r.dup_of IS NULL AND COALESCE(r.internal_only,0)=0 AND q.qtype IN ('multi','choice')"""
rows=c.execute("SELECT q.id,q.stem,q.options "+base).fetchall()
b80=[]; b120=[]
for i,st,op in rows:
    try: ol=json.loads(op or '[]')
    except Exception: continue
    if not ol: continue
    mx=max(len(str(x)) for x in ol)
    if 80<mx<=120: b80.append((i,mx,ol))
    elif 120<mx<=250: b120.append((i,mx,ol))
random.seed(1)
print('=== 80–120 字抽样 6 条 ===')
for i,mx,ol in random.sample(b80,6):
    long=[x for x in ol if len(str(x))==mx][0]
    print('[%d] max=%d 选项数=%d' % (i,mx,len(ol)))
    print('   长项:', str(long)[:110])
print()
print('=== 120–250 字抽样 4 条 ===')
for i,mx,ol in random.sample(b120,4):
    long=[x for x in ol if len(str(x))==mx][0]
    print('[%d] max=%d 选项数=%d' % (i,mx,len(ol)))
    print('   长项:', str(long)[:130])
