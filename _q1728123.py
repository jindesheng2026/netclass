import sys, re, os, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    r=c.execute('select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.analysis,q.images,q.pickable,r.name,r.path from questions q join resources r on r.id=q.resource_id where q.id=?',[1728123]).fetchone()
print('qid=%s rid=%s seq=%s %s | %s'%(r[0],r[1],r[2],r[3],r[9]))
print('卷:',r[10])
print('pickable=%s'%r[8])
print('[题干]',r[4])
print('[答案]',r[5])
print('[解析]',(r[6] or '')[:300])
print('[images]',r[7])
refs=set(re.findall(r'【IMG:([^】]+)】', (r[4] or '')+(r[5] or '')+(r[6] or '')))
print('【IMG】引用:',sorted(refs))
media=r'E:\jin\netclass\data\media\%s'%r[1]
print('media 目录存在:',os.path.isdir(media))
try: arr=json.loads(r[7] or '[]')
except Exception: arr=[]
print('images 数组:',arr[:10],'共',len(arr))
for n in list(refs)+arr[:10]:
    p=os.path.join(media, os.path.basename(n))
    print('  ',n,'->',os.path.exists(p))
