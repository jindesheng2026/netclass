import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
print('全库 pending 按科目:')
for r in db.qall("select coalesce(nullif(subject,''),'空') s, count(*) n from resources where parse_status='pending' group by 1 order by n desc"):
    print('  %-6s %d' % (r['s'], r['n']))
print()
print('全库 pending 语文/英语 按路径前缀:')
for r in db.qall("select substr(path,1,46) p, subject, count(*) n from resources where parse_status='pending' and subject in ('语文','英语') group by 1,2 order by n desc limit 12"):
    print('  %-6s %4d  %s' % (r['subject'], r['n'], r['p']))
