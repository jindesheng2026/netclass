import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
print('全库 pending 按科目:')
for r in db.qall("select coalesce(nullif(subject,''),'空') s, count(*) n from resources where parse_status='pending' group by 1 order by n desc"):
    print('  %-6s %d' % (r['s'], r['n']))
print('空科目按扩展:')
for r in db.qall("select ext, count(*) n from resources where parse_status='pending' and coalesce(subject,'')='' group by 1 order by n desc limit 8"):
    print('  %-8s %d' % (r['ext'], r['n']))
