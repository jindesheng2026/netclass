# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    c.execute('drop table if exists _exp3_bak')
    c.execute('create table _exp3_bak as select * from questions where id=1722665')
    r=c.execute('select stem,answer,analysis from questions where id=1722665').fetchone()
    def fx(s):
        s=s or ''
        s=s.replace(u'﹣2xm﹣ny²与3x4y²m+n', u'﹣2x^(m-n)y²与3x⁴y^(2m+n)')
        s=s.replace(u'﹣2xm﹣ny²', u'﹣2x^(m-n)y²')
        s=s.replace(u'3x4y²m+n', u'3x⁴y^(2m+n)')
        s=re.sub(u'\\n?七、无理数（共1小题）\\s*$','',s)
        return s
    c.execute('update questions set stem=?,answer=?,analysis=? where id=1722665',[fx(r[0]),fx(r[1]),fx(r[2])])
    c.commit()
    print('题干:',repr(c.execute('select stem from questions where id=1722665').fetchone()[0]))
    print('答案:',repr(c.execute('select answer from questions where id=1722665').fetchone()[0]))
    print('解析:',repr(c.execute('select substr(analysis,1,90) from questions where id=1722665').fetchone()[0]))
