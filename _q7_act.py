# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    c.execute('drop table if exists _q7_bak')
    c.execute('create table _q7_bak as select * from questions where id in (1263507,1920473)')
    print('备份',c.execute('select count(*) from _q7_bak').fetchone()[0])
    c.execute("update questions set pickable=0,txt_bad='题干公式空位(矢量未抽取)',txt_reason='绝对值内数值丢失，题干与选项均为空位' where id=1263507")
    c.execute("update questions set pickable=0,txt_bad='PDF分式竖向排版拆行',txt_reason='y=k/x 分母 x 掉到单独一行，y1/y2 变 y1/y²，无法可靠重组' where id=1920473")
    # 1685630 解析上标
    rows=c.execute('select id,stem,answer,analysis from questions where id=1685630').fetchone()
    al=rows[3] or ''
    nal=al.replace(u'（﹣3）2b',u'（﹣3）²b')
    c.execute('update questions set analysis=? where id=1685630',[nal])
    c.commit()
    print('池内',c.execute('select sum(pickable) from questions').fetchone()[0])
    print('1685630 解析 ->',repr(c.execute('select analysis from questions where id=1685630').fetchone()[0]))
