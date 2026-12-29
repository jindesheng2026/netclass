import sqlite3, json, collections, os
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
n=0; ext=collections.Counter(); ex=[]
for i,im in c.execute("""SELECT q.id,q.images FROM questions q JOIN resources r ON r.id=q.resource_id
   WHERE r.subject='数学' AND r.grade LIKE '%年级' AND r.dup_of IS NULL
     AND COALESCE(r.internal_only,0)=0 AND COALESCE(q.opts_bad,0)=0"""):
    try: L=json.loads(im or '[]')
    except: L=[]
    for f in L:
        e=os.path.splitext(str(f))[1].lower(); ext[e]+=1
        if e in ('.wmf','.emf'): n+=1
print('池内图片扩展名分布:', ext.most_common(8))
print('emf/wmf 引用总数:', n)
