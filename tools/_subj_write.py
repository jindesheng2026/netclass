import sys, re, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,size from resources where parse_status='pending' and coalesce(subject,'')=''")
SUB = [('语文',['语文']),('英语',['英语']),('数学',['数学','奥数']),('物理',['物理']),('化学',['化学']),
       ('生物',['生物']),('历史',['历史']),('地理',['地理']),('道法',['道法','道德与法治']),('科学',['科学'])]
def stage(p):
    if '高中' in p: return '高中'
    if '小学' in p or '小升初' in p: return '小学'
    if '初中' in p or '中考' in p: return '初中'
    return ''
def subject(r):
    p=r['path'] or ''; n=r['name'] or ''
    for sj, keys in SUB:
        if any(k in p for k in keys): return sj
    for sj, keys in SUB:
        if any(k in n for k in keys): return sj
    return ''
n_s=n_g=0
for r in rows:
    sj = subject(r); st = stage(r['path'] or '')
    if sj or st:
        db.execute("update resources set subject=coalesce(nullif(subject,''),?), stage=coalesce(nullif(stage,''),?) where id=?", (sj or None, st or None, r['id']))
        if sj: n_s+=1
        if st: n_g+=1
print('写入科目', n_s, '写入学段', n_g)
for r in db.qall("select coalesce(nullif(subject,''),'空') s, coalesce(nullif(stage,''),'空') g, count(*) n from resources where parse_status='pending' group by 1,2 order by n desc limit 14"):
    print('  %-5s %-5s %d' % (r['s'], r['g'], r['n']))
