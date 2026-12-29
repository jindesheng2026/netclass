import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows=list(csv.DictReader(open('data/待解析_数理化_剩余.csv',encoding='utf-8-sig')))
ids=[int(r['id']) for r in rows]; ph=','.join('?'*len(ids))
db.execute("update resources set parse_status='skipped', parse_msg='扫描版PDF(无文字层)，按严格口径不入库', internal_only=1 where id in (%s) and parse_status in ('scanned','failed')"%ph, ids)
print('剩余 pending 数理化:', db.q1("select count(*) n from resources where parse_status='pending' and subject in ('数学','物理','化学')")['n'])
for sj in ('数学','物理','化学'):
    r=db.q1("""select count(*) c, sum(question_count) qn, sum(answer_count) an,
       sum(case when parse_status='parsed' then 1 else 0 end) p,
       sum(case when parse_status='skipped' then 1 else 0 end) s
       from resources where subject=?""",(sj,))
    print('%s：%d 卷，parsed %d，skipped %d，题 %d，答 %d' % (sj, r['c'], r['p'], r['s'], r['qn'] or 0, r['an'] or 0))
r=db.q1("select count(*) n from resources where parse_status='pending'")
print('全库 pending:', r['n'])
