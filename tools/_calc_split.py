import sqlite3, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select id,name,ext,parse_status,coalesce(parse_msg,''),coalesce(path,'') from resources
 where is_calc=1 and coalesce(question_count,0)=0 and parse_status in ('failed','scanned')
 order by parse_status, ext, name""").fetchall()
scan=[r for r in rows if r[3]=='scanned' or '扫描' in r[4]]
fail=[r for r in rows if r not in scan]
print('扫描/图片版', len(scan), ' 非扫描可重跑', len(fail), ' 合计', len(rows))
for path,data,head in [(r'E:\jin\netclass\data\export\计算训练_扫描版待OCR_20261205.csv',scan,['资源id','卷名','扩展名','状态','原因','路径']),
                       (r'E:\jin\netclass\data\export\计算训练_非扫描可重跑_20261205.csv',fail,['资源id','卷名','扩展名','状态','原因','路径'])]:
    with open(path,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(head); w.writerows(data)
print('ext 分布(非扫描)', {})
from collections import Counter
print(Counter(r[2] for r in fail))
print(Counter(r[4] for r in fail))
