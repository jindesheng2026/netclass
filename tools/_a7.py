import csv,io,os,sqlite3,collections,fitz,sys
sys.stderr=open(os.devnull,'w')
p=r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
rows=[r for r in csv.DictReader(io.open(p,encoding='utf-8-sig')) if r['级别']=='A']
def f(x):
    try: return float(x)
    except: return 0.0
need=[int(r['卷id']) for r in rows if f(r['FFFD%'])>=0.5]
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
recs={r[0]:r for r in c.execute("select id,text_len,path,parse_status,question_count from resources")}
tl=[(i,recs[i][1] or 0) for i in need if i in recs]
tl.sort(key=lambda x:x[1])
print('112 卷 text_len 中位',tl[len(tl)//2][1],'min',tl[0][1],'max',tl[-1][1])
print('text_len<200',sum(1 for _,v in tl if v<200),' / 112')
for rid in need[:4]:
    r=recs.get(rid)
    if not r: continue
    path=r[2]
    try: d=fitz.open(path)
    except Exception as e:
        print('---',rid,'打不开',str(e)[:60]); continue
    pg=d[0]; txt=pg.get_text('text')
    print('---',rid,os.path.basename(path)[:38],'页',d.page_count,'题',r[4],'text_len',r[1],'状态',r[3])
    print('   首页 图',len(pg.get_images(full=True)),'字数',len(txt),'FFFD',txt.count('\ufffd'))
    print('   前80字',repr(txt[:80]))
    d.close()
