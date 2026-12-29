import sqlite3, csv, json, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
rd=list(csv.reader(open(r'E:\jin\netclass\data\export\题型误判修复_明细_20261205.csv',encoding='utf-8-sig')))[1:]
sus=[]
for r in rd:
    if not r: continue
    qid,old,head,opts,_=r[0],r[1],r[2],json.loads(r[3]),r[4]
    bad=[]
    for o in opts:
        if re.search(r'[（）()]',o) and len(o)>12: bad.append(o)
        elif re.search(r'^[A-D]\s*[．.、]',o): bad.append(o)
        elif len(o)>45: bad.append(o)
        elif o.count('，')>=4: bad.append(o)
    if bad: sus.append((qid,old,head,json.dumps(opts,ensure_ascii=False),bad[0][:40]))
print('可疑',len(sus),'/',len(rd))
for s in sus[:10]: print(' ',s[0],s[4],'|',s[2][-40:])
with open(r'E:\jin\netclass\data\export\题型误判_可疑回滚_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','原题型','新题干','新选项','可疑项']); w.writerows(sus)
