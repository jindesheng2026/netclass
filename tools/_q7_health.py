# -*- coding: utf-8 -*-
"""跑动中体检：failed / noanswer / pending 挂起的具体原因"""
import sqlite3, os, collections
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'
print('状态分布:')
for r in c.execute("select parse_status,count(*) n,sum(question_count) q from resources where path like ? group by parse_status", (PAT,)):
    print('  %-10s %5d 卷 %7d 题' % (r['parse_status'], r['n'], r['q'] or 0))
print('\nfailed 原因 top:')
for r in c.execute("""select substr(coalesce(parse_msg,'(空)'),1,60) m,count(*) n from resources
                      where path like ? and parse_status='failed' group by m order by n desc limit 8""", (PAT,)):
    print('  %4d  %s' % (r['n'], r['m']))
print('\npending(挂起) 原因 top:')
for r in c.execute("""select substr(coalesce(parse_msg,'(空)'),1,60) m,count(*) n from resources
                      where path like ? and parse_status='pending' and parse_msg is not null group by m order by n desc limit 8""", (PAT,)):
    print('  %4d  %s' % (r['n'], r['m']))
print('\nnoanswer 样例 msg:')
for r in c.execute("select name,parse_msg,question_count from resources where path like ? and parse_status='noanswer' limit 4", (PAT,)):
    print('  %s | %s' % (r['name'][:40], (r['parse_msg'] or '')[:60]))
