# -*- coding: utf-8 -*-
import csv, os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db
db.connect()
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', '待解析_数理化_严格.csv'), encoding='utf-8-sig')))
ids = [int(r['id']) for r in rows]
ph = ','.join('?' * len(ids))
print('=== 严格批 264 卷 状态 ===')
for r in db.qall("""select parse_status, subject, count(*) n, sum(question_count) q, sum(answer_count) a
                    from resources where id in (%s) group by 1,2 order by n desc""" % ph, ids):
    print('  %-10s %-4s %3d 卷 题%6s 答%6s' % (r['parse_status'], r['subject'], r['n'], r['q'], r['a']))
print()
print('=== 失败明细 ===')
for r in db.qall("""select id, subject, name, parse_msg from resources
                    where id in (%s) and parse_status='failed' order by subject""" % ph, ids):
    print('  %-7s %-4s %-46s %s' % (r['id'], r['subject'], r['name'][:46], (r['parse_msg'] or '')[:70]))
print()
print('=== parsed 但答案率低的（<30%）前 20 ===')
for r in db.qall("""select id, subject, name, question_count q, answer_count a from resources
                    where id in (%s) and parse_status='parsed' and question_count>0
                      and answer_count*1.0/question_count < 0.3
                    order by a*1.0/q limit 20""" % ph, ids):
    print('  %-7s %-4s %-44s %3d题 %3d答' % (r['id'], r['subject'], r['name'][:44], r['q'], r['a']))
