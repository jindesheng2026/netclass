import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows=list(csv.DictReader(open('data/待解析_语文英语_文档批.csv',encoding='utf-8-sig')))
ids=[int(r['id']) for r in rows]
ph=','.join('?'*len(ids))
tot=db.q1("select count(*) n from questions where resource_id in (%s)"%ph, ids)
ans=db.q1("select count(*) n from questions where resource_id in (%s) and has_answer=1"%ph, ids)
print('本批入库题 %d，有答案 %d（%.1f%%）' % (tot['n'], ans['n'], ans['n']/tot['n']*100))
ok=db.q1("select count(*) n from resources where id in (%s) and parse_status='parsed' and answer_count>=3"%ph, ids)
print('合格卷:', ok['n'])
for sj in ('语文','英语'):
    r=db.q1("""select count(*) c, sum(question_count) qn, sum(answer_count) an,
      sum(case when parse_status='parsed' then 1 else 0 end) p from resources where subject=? and coalesce(parse_status,'') not in ('skipped','pending')""",(sj,))
    print('%s 全库：%d 卷 / %d 题 / %d 答（%.1f%%），parsed %d 卷' % (sj, r['c'], r['qn'] or 0, r['an'] or 0, (r['an'] or 0)/(r['qn'] or 1)*100, r['p']))
r=db.q1("select count(*) n from resources where parse_status='pending'")
print('全库仍 pending:', r['n'])
