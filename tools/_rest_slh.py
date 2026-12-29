import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,size,subject from resources where parse_status='pending' and subject in ('数学','物理','化学')")
print('剩余 pending', len(rows))
out='data/待解析_数理化_剩余.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','name','path','ext','size'])
    for r in rows: w.writerow([r['id'],r['name'],r['path'],r['ext'],r['size']])
for r in rows: print('  ', r['subject'], (r['name'] or '')[:62])
