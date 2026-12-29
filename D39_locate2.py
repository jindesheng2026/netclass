# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
def show(rid, probes):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    doc=fitz.open(r['path'])
    for i,pg in enumerate(doc):
        t=re.sub(r'\s+',' ',pg.get_text())
        if any(k in t for k in probes):
            print(' p%d: %s'%(i+1,t[:110]))
    doc.close()
print('== 740915 人教绝对值 =='); show(740915,['如果','绝对值的意义'])
print('== 740988 冀教代数式 =='); show(740988,['互为相反数','代数式的值'])
print('== 741051 北京版 =='); show(741051,['有理数','分类讨论'])
con.close()
