import sqlite3, sys, os
sys.path.insert(0, r'E:\jin\netclass\tools'); os.chdir(r'E:\jin\netclass\tools')
import fix_empty_subject as F
c=sqlite3.connect(F.DB, timeout=60); c.text_factory=str; cur=c.cursor()
for rid in (45113, 53640, 4696, 5129, 660):
    r=cur.execute("select id,name,path,subject,parse_status,stage,grade,category from resources where id=?",(rid,)).fetchone()
    print(rid, '|', (r[1] or '')[:34], '| subject=', repr(r[3]), '| status=', r[4], '| stage=', r[5], r[6], r[7])
    print('    命中', F.pick_by_path(r[1], r[2]))
