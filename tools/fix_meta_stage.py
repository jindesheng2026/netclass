import sqlite3, json, time
t0=time.time()
ids=json.load(open('data/_meta_fix_grade.json',encoding='utf-8'))
c=sqlite3.connect("data/app.db",timeout=90)
c.execute("PRAGMA journal_mode=WAL")
GRADES=('一年级','二年级','三年级','四年级','五年级','六年级','七年级','八年级','九年级','高一','高二','高三')
def seg(path):
    import re
    parts=re.split(r'[\\/]', path or '')
    return next((p for p in parts if p in GRADES),None)
def stage_of(g):
    if g in ('一年级','二年级','三年级','四年级','五年级','六年级'): return '小学'
    if g in ('七年级','八年级','九年级'): return '初中'
    return '高中'
n=0; log=open('data/_meta_fix_log.csv','w',encoding='utf-8-sig')
log.write('id,name,old_grade,new_grade\n')
for rid in ids:
    r=c.execute("select name,path,grade from resources where id=?",(rid,)).fetchone()
    if not r: continue
    g=seg(r[1])
    if not g or g==r[2]: continue
    c.execute("update resources set grade=?, stage=? where id=?",(g,stage_of(g),rid))
    log.write('%d,"%s",%s,%s\n'%(rid,(r[0] or '').replace('"',"'"),r[2],g))
    n+=1
c.commit(); log.close()
print("修正年级字段 %d 卷，%.1f 秒" % (n,time.time()-t0))
from collections import Counter
print("新的年级分布(全库):", Counter(r[0] for r in c.execute("select grade from resources")).most_common(8))
print("\n检查是否还有「小学目录里的初中卷」这类明显错配:")
import re
bad=0
for rid,path,name,stage,grade in c.execute("select id,path,name,stage,grade from resources"):
    parts=re.split(r'[\\/]', path or '')
    d=next((p for p in parts if p in ('小学','初中','高中')),None)
    if d and stage and d!=stage:
        bad+=1
print("   目录学段≠字段 仍在:", bad, "卷（多为文件放错目录，未改库）")
c.close()
