# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(732902,)).fetchone()
doc=pymupdf.open(r[0])
t=doc[14].get_text()
i=t.find('3．下列不等式组')
print(t[i:i+520].replace('\n',' '))
doc.close(); con.close()
