import sqlite3,fitz,sys
sys.stderr=open('nul','w')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str
path=c.execute("select path from resources where id=731120").fetchone()[0]
d=fitz.open(path)
print('页数',d.page_count)
for i in range(min(6,d.page_count)):
    t=d[i].get_text('text')
    if '解方程' in t:
        print('页',i+1,'含解方程；片段:',repr(t[max(0,t.find('解方程')-60):t.find('解方程')+260]))
        pix=d[i].get_pixmap(dpi=200); out=r'E:\jin\netclass\data\export\_p731120_%d.png'%(i+1); pix.save(out)
        print(' 已存图',out,pix.width,'x',pix.height)
d.close()
