# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, docx
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 1746717 原文
    p=c.execute('select path from resources where id=735570').fetchone()[0]
    print('1746717 docx',p)
    d=docx.Document(p)
    ps=[x.text for x in d.paragraphs if x.text.strip()]
    for i,t in enumerate(ps):
        if '整数' in t and '2021' in t.replace(' ','') or 'c﹣a' in t or 'c-a' in t:
            print('  para',i,'|',t[:200])
    for i,t in enumerate(ps):
        if '0或2' in t or '0或2' in t.replace(' ',''):
            print('  解析 para',i,'|',t[:200])
    print()
    # 1699528
    r=c.execute('select stem,analysis from questions where id=1699528').fetchone()
    print('1699528 STEM:',r[0])
    print('1699528 ANL:',r[1])
