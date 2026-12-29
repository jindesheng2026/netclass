import sqlite3, time, csv, sys
from concurrent.futures import ProcessPoolExecutor
W="stage='初中' and subject in ('物理','化学') and dup_of is null"
def work(item):
    rid,path,ext=item
    try:
        if ext=='.pdf':
            import pymupdf
            d=pymupdf.open(path); n=d.page_count
            idx=list(range(min(3,n)))+ (list(range(n-2,n)) if n>5 else [])
            txt=''.join(d[i].get_text() for i in idx); d.close()
            c=len(txt.strip())
            return (rid,ext,n,c,'扫描无文字' if c<50 else ('文字很少' if c<400 else '有文字层'))
        if ext=='.docx':
            import textkit
            lines,_=textkit.extract_text_lines(path,None,'x'); c=len(''.join(lines).strip())
            return (rid,ext,0,c,'扫描无文字' if c<50 else ('文字很少' if c<400 else '有文字层'))
        return (rid,ext,0,-1,'其他')
    except Exception as e:
        return (rid,ext,0,-2,'打开失败')
if __name__=='__main__':
    c=sqlite3.connect("data/app.db")
    rows=[(r[0],r[1],(r[2] or '').lower()) for r in c.execute("select id,path,ext from resources where "+W)]
    print("普查 %d 卷" % len(rows), flush=True)
    t0=time.time(); out=[]
    with ProcessPoolExecutor(max_workers=12) as ex:
        for r in ex.map(work, rows, chunksize=8): out.append(r)
    with open('data/物理化学_文字层普查.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['id','ext','pages','chars','kind'])
        for r in out: w.writerow(r)
    from collections import Counter
    print("耗时 %.1f 分钟" % ((time.time()-t0)/60))
    print("\n== 格式 × 文字层 ==")
    for k,v in sorted(Counter((r[1],r[4]) for r in out).items(), key=lambda z:-z[1]):
        print("   %-6s %-10s %5d" % (k[0],k[1],v))
    print("\n总页数:", sum(r[2] for r in out if r[2]>0))
