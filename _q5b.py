# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, pymupdf
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    al=c.execute("select analysis from questions where id=1697080").fetchone()[0]
    print('=== q1697080 解析尾部 ===')
    print(al[-700:].replace('\n','|'))
    for qid,key in ((1883521,'方程'),(1889656,'计算')):
        pth=c.execute("select rs.path from questions q join resources rs on rs.id=q.resource_id where q.id=?",[qid]).fetchone()[0]
        print()
        print('=== q%d PDF %s'%(qid,pth[-40:]))
        doc=pymupdf.open(pth)
        for i in range(doc.page_count):
            t=doc[i].get_text()
            if qid==1883521 and '的解是' in t:
                j=t.find('的解是')
                print('p%d:'%(i+1), t[max(0,j-260):j+120].replace('\n','⏎'))
                break
            if qid==1889656 and '绥化' in t and '计算' in t:
                j=t.find('计算')
                print('p%d:'%(i+1), t[max(0,j-80):j+420].replace('\n','⏎'))
                break
        doc.close()
