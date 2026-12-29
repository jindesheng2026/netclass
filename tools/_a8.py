import sqlite3,fitz,os,sys
sys.stderr=open(os.devnull,'w')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str
path=c.execute("select path from resources where id=732244").fetchone()[0]
d=fitz.open(path)
for pno in (5,6,20):
    pg=d[pno]; txt=pg.get_text('text'); imgs=pg.get_images(full=True)
    print('页%d 图%d 字数%d FFFD%d'%(pno+1,len(imgs),len(txt),txt.count('\ufffd')))
    print('   前120字',repr(txt[:120]))
d.close()
path2=c.execute("select path from resources where id=737433").fetchone()[0]
d=fitz.open(path2)
for pno in (3,10):
    pg=d[pno]; txt=pg.get_text('text'); imgs=pg.get_images(full=True)
    print('737433 页%d 图%d 字数%d FFFD%d'%(pno+1,len(imgs),len(txt),txt.count('\ufffd')))
    print('   前100字',repr(txt[:100]))
d.close()
