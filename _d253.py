# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import py_compile, db
py_compile.compile(r'E:\jin\netclass\app.py', doraise=True)
print('compile OK')
# 补 1737078 题干缺句
MISS=u'如图是华师版九年级上册数学教材第80页的第3题，请完成这道题的证明．'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('drop table if exists _q390_bak')
    c.execute('create table _q390_bak as select id,stem,analysis from questions where id=1737078')
    s=c.execute('select stem from questions where id=1737078').fetchone()[0]
    if MISS in s:
        print('句已存在，跳过')
    else:
        s2=s.replace(u'【教材呈现】\n【IMG:', u'【教材呈现】\n'+MISS+u'\n【IMG:',1)
        if s2==s:
            print('模式未命中，stem 首 40 字:',repr(s[:40]))
        else:
            c.execute('update questions set stem=? where id=1737078',[s2]); c.commit()
            print('补句后:',repr(s2[:110]))
