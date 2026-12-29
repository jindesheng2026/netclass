import sys, re, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows=[r for r in db.qall("select id,name,path,ext,size from resources where parse_status='pending' and coalesce(subject,'')='' and lower(ext) in ('.doc','.docx','.pdf')") if re.search(r'湘西|张家界|永州|郴州|绵阳', r['name'] or '')]
print(len(rows))
with open('data/待解析_空科目_初中卷.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','name','path','ext','size'])
    for r in rows: w.writerow([r['id'],r['name'],r['path'],r['ext'],r['size']])
for r in rows: print('  ', (r['name'] or '')[:54], '|', (r['path'] or '')[-36:])
