import sqlite3,fitz,sys
sys.stderr=open('nul','w')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str
path,name=c.execute("select path,name from resources where id=737721").fetchone()
d=fitz.open(path)
print('页数',d.page_count)
out=r'E:\jin\netclass\data\export\_p737721_1.png'
pg=d[0]; pix=pg.get_pixmap(dpi=200); pix.save(out)
print('已存',out,pix.width,'x',pix.height)
txt=pg.get_text('text')
print('文本前 200:',repr(txt[:200]))
d.close()
