import sys, os, csv
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
print('全库 pending:', db.q1("select count(*) n from resources where parse_status='pending'")['n'])
q = """select coalesce(nullif(stage,''),'未分') g, coalesce(nullif(subject,''),'未分') s,
 count(*) c,
 sum(case when parse_status='parsed' then 1 else 0 end) p,
 sum(case when parse_status='noanswer' then 1 else 0 end) na,
 sum(case when parse_status='skipped' then 1 else 0 end) sk,
 sum(case when parse_status='failed' then 1 else 0 end) fa,
 sum(case when parse_status='parsed' then question_count else 0 end) qn,
 sum(case when parse_status='parsed' then answer_count else 0 end) an
 from resources group by 1,2 order by 1, 9 desc"""
rows = db.qall(q)
print('%-5s %-4s %7s %7s %6s %7s %5s %9s %9s %6s' % ('学段','科目','卷','已解析','无答','已放弃','失败','题','答','答案率'))
for r in rows:
    rate = (r['an'] or 0)/(r['qn'] or 1)*100
    print('%-5s %-4s %7d %7d %6d %7d %5d %9d %9d %5.1f%%' % (r['g'], r['s'], r['c'], r['p'] or 0, r['na'] or 0, r['sk'] or 0, r['fa'] or 0, r['qn'] or 0, r['an'] or 0, rate))
with open('data/export/全库入库总表_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['学段','科目','卷数','已解析','无答案','已放弃','失败','题数','答案数','答案率'])
    for r in rows:
        w.writerow([r['g'],r['s'],r['c'],r['p'] or 0,r['na'] or 0,r['sk'] or 0,r['fa'] or 0,r['qn'] or 0,r['an'] or 0,'%.1f%%'%((r['an'] or 0)/(r['qn'] or 1)*100)])
print('已写 data/export/全库入库总表_20261205.csv')
