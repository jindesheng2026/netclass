import csv,io,os,sqlite3,collections,fitz,sys
sys.stderr=open(os.devnull,'w')
p=r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
rows=[r for r in csv.DictReader(io.open(p,encoding='utf-8-sig')) if r['级别']=='A']
def f(x):
    try: return float(x)
    except: return 0.0
need=[int(r['卷id']) for r in rows if f(r['FFFD%'])>=0.5]
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
info={r[0]:(r[1],r[2],r[3]) for r in c.execute("select id,text_len,path,parse_status from resources")}
tl=[(i,info[i][0] or 0) for i in need if i in info]
tl.sort(key=lambda x:x[1])
print('112 卷 text_len 中位',tl[len(tl)//2][1],'最小',tl[0][1],'最大',tl[-1][1])
print('text_len<200 的卷',sum(1 for _,v in tl if v<200))
# 抽 3 卷看图片与文字
for rid in need[:3]:
    rec=info.get(rid)
    if not rec: continue
    try: d=fitz.open(rec[2])
    except Exception as e: print(rid,'打不开'); continue
    pg=d[0]
    imgs=pg.get_images(full=True)
    txt=pg.get_text('text')
    print('---',rid,os.path.basename(rec[2])[:40],'页',d.page_count,'text_len',rec[0])
    print('   首页图数',len(imgs),'首页文字数',len(txt),'FFFD数',txt.count('\ufffd'))
    print('   首页前 80 字',repr(txt[:80]))
    d.close()
