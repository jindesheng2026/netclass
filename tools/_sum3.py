import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
for g in ('初中','小学','高中'):
    r=db.q1("""select count(*) c, sum(case when parse_status='parsed' then 1 else 0 end) p,
      sum(case when parse_status='skipped' then 1 else 0 end) s,
      sum(case when parse_status='parsed' then question_count else 0 end) qn,
      sum(case when parse_status='parsed' then answer_count else 0 end) an from resources where stage=?""",(g,))
    print('%s：%d 卷，parsed %d，skipped %d，题 %d，答 %d（%.1f%%）' % (g, r['c'], r['p'] or 0, r['s'] or 0, r['qn'] or 0, r['an'] or 0, (r['an'] or 0)/(r['qn'] or 1)*100))
r=db.q1("select count(*) c, sum(question_count) qn, sum(answer_count) an from resources where parse_status='parsed'")
print('全库：parsed %d 卷，题 %d，答 %d（%.1f%%）' % (r['c'], r['qn'] or 0, r['an'] or 0, (r['an'] or 0)/(r['qn'] or 1)*100))
