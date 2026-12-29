import sys, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,path,name,ext,subject,size from resources where parse_status='pending' and subject in ('数学','物理','化学') and lower(ext) in ('.doc','.docx','.pdf')")
print('文档类', len(rows))
for r in rows:
    p = (r['path'] or '').replace('D:' + chr(92) + '资料库' + chr(92) + '01 教学资源' + chr(92), '')
    print('  %-4s %-56s | %s' % (r['subject'], (r['name'] or '')[:54], p[:64]))
