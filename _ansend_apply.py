# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db, csv
csv.field_size_limit(1<<30)
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\解析末尾残缺_20261214.csv',encoding='utf-8-sig')))[1:]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n1=n2=0
    for r in rows:
        qid=int(r[0]); typ=r[3]
        reason=u'解析末尾残标(【解答】解后无内容)' if typ==u'残标' else u'解析末尾丢值(公式图未抽取)'
        c.execute("update questions set txt_reason=? where id=?",[reason,qid])
        if typ==u'残标': n1+=1
        else: n2+=1
    c.commit()
    cnt=c.execute("select txt_reason,count(*) from questions where txt_reason like '解析末尾%' group by 1").fetchall()
    print('打标完成:',[(tuple(x)) for x in cnt])
