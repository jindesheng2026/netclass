# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
# G6 rid739555 p24 第7题完整
r=con.execute('SELECT path FROM resources WHERE id=?',(739555,)).fetchone()
doc=pymupdf.open(r[0])
t=doc[23].get_text(); i=t.find('7．下列等式变形错误')
print('=== G6 p24 ==='); print(t[i:i+430].replace('\n',' '))
doc.close()
# G5 rid732377 p12 第3题
r=con.execute('SELECT path FROM resources WHERE id=?',(732377,)).fetchone()
doc=pymupdf.open(r[0])
t=doc[11].get_text(); i=t.find('3．下列由三条线段')
print('=== G5 p12 ==='); print(t[i:i+330].replace('\n',' '))
doc.close()
# G7 rid741182 p40-p41
r=con.execute('SELECT path FROM resources WHERE id=?',(741182,)).fetchone()
doc=pymupdf.open(r[0])
for pno in (39,40):
    t=doc[pno].get_text(); i=t.find('15．')
    print('=== G7 p',pno+1,'==='); print(t[i:i+360].replace('\n',' ') if i>=0 else 'no15')
doc.close()
con.close()
