import sys; sys.stderr=open('nul','w')
import fitz,sqlite3,re
FF=chr(0xFFFD)
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
for rid in (732244,45336,48729):
    p=c.execute("select path,name from resources where id=?",(rid,)).fetchone()
    d=fitz.open(p[0])
    n=0; sample=None
    for i in range(d.page_count):
        t=d[i].get_text('text')
        k=t.count(FF); n+=k
        if k and sample is None:
            j=t.find(FF); sample=(i+1,repr(t[max(0,j-90):j+90]))
    print('卷%s %s | 页%d | 新fitz FFFD=%d' % (rid,(p[1] or '')[:30],d.page_count,n))
    if sample: print('   样例 页%d %s'%(sample[0],sample[1]))
    d.close()
print('--- 732244 第1页「如果」句')
d=fitz.open(c.execute("select path from resources where id=732244").fetchone()[0])
t=d[0].get_text('text'); j=t.find('如果')
print(repr(t[max(0,j-20):j+160]))
