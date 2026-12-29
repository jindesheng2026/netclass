import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows=list(csv.DictReader(open('data/待解析_初中段_试卷.csv',encoding='utf-8-sig')))
ids=[int(r['id']) for r in rows]; ph=','.join('?'*len(ids))
for r in db.qall("select id,subject,name,question_count qn,answer_count an,parse_status st from resources where id in (%s) order by answer_count desc"%ph, ids):
    print('%-8s %-4s 题%-3d 答%-3d %s' % (r['st'], r['subject'], r['qn'] or 0, r['an'] or 0, (r['name'] or '')[:50]))
# 全库 pending 汇总（按学段/科目）
print()
print('=== 全库 pending 按 学段×科目 ===')
for r in db.qall("select coalesce(nullif(stage,''),'空') g, coalesce(nullif(subject,''),'空') s, count(*) n from resources where parse_status='pending' group by 1,2 order by n desc"):
    print('  %-5s %-5s %d' % (r['g'], r['s'], r['n']))
print('pending 合计', db.q1("select count(*) n from resources where parse_status='pending'")['n'])
