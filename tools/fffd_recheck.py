import sys,os,collections,csv; sys.stderr=open('nul','w')
import fitz,sqlite3
FF=chr(0xFFFD)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str
rows=c.execute("select id,resource_id,stem,options,answer,analysis from questions").fetchall()
per=collections.Counter()
for qid,rid,s,o,a,an in rows:
    k=((s or '')+(o or '')+(a or '')+(an or '')).count(FF)
    if k: per[rid]+=k
print('库内含FFFD卷',len(per),'字符',sum(per.values()))
ok=0; bad=[]; miss=[]
for rid,kn in per.items():
    p=c.execute("select path,name from resources where id=?",(rid,)).fetchone()
    if not p or not p[0] or not os.path.exists(p[0]): miss.append((rid,kn,'文件不在')); continue
    try: d=fitz.open(p[0])
    except: miss.append((rid,kn,'打不开')); continue
    n=0
    for i in range(d.page_count):
        try: n+=d[i].get_text('text').count(FF)
        except: pass
    d.close()
    if n==0: ok+=1
    else: bad.append((rid,kn,n,(p[1] or '')[:36]))
print('新fitz重抽后 FFFD 归零:',ok,'卷 | 仍然有:',len(bad),'卷 | 打不开/缺失:',len(miss))
bad.sort(key=lambda x:-x[2])
print('--- 真丢字 top10')
for x in bad[:10]: print('  卷%s 库内%d 新抽%d %s'%(x[0],x[1],x[2],x[3]))
with open(r'E:\jin\netclass\data\export\FFFD_新fitz复检_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['卷id','库内FFFD','新fitz FFFD','判定','卷名'])
    for rid,kn in per.items():
        hit=[b for b in bad if b[0]==rid]; m=[x for x in miss if x[0]==rid]
        if m: w.writerow([rid,kn,'',m[0][2],''])
        elif hit: w.writerow([rid,kn,hit[0][2],'真丢字',hit[0][3]])
        else: w.writerow([rid,kn,0,'可重抽修',''])
print('清单 -> FFFD_新fitz复检_20261205.csv')
