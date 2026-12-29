import csv, json, re, sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rd=list(csv.reader(open(r'E:\jin\netclass\data\export\题型误判修复_明细_20261205.csv',encoding='utf-8-sig')))[1:]
bad=[]
for r in rd:
    if not r: continue
    for o in json.loads(r[3]):
        if re.search(r'[ABCD]\s*[．.、]',o) or re.search(r'（\d+\s*分）',o):
            bad.append((r[0],r[1],r[2],r[3],o)); break
for qid,old,head,opts,o in bad:
    cur.execute("update questions set cond_bad=1,cond_reason='题型误判-选项提取错位',pickable=0 where id=?",(qid,))
c.commit()
with open(r'E:\jin\netclass\data\export\题型误判_错位出池_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','原题型','新题干','新选项','错位项']); w.writerows(bad)
print('出池',len(bad))
