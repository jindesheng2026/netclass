# -*- coding: utf-8 -*-
import sys, re, csv, random
sys.path.insert(0,r'E:\jin\netclass')
import db
# 1) 4 条立即出池
IDS=[2135762,1849846,2126889,2107730]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    if not c.execute("select count(*) from sqlite_master where name='_formula_gap_bak'").fetchone()[0]:
        c.execute("create table _formula_gap_bak as select * from questions where id in (%s)"%','.join('?'*len(IDS)),IDS)
        c.commit(); print('备份 _formula_gap_bak 已建')
    for qid in IDS:
        c.execute("update questions set pickable=0, txt_bad=?, txt_reason=? where id=?",
                  ['题干公式空位(矢量未抽取)','题干关键数值/公式丢失或乱序，不可用',qid])
    c.commit()
    print('4 条已出池')
    print('池内:',c.execute('select sum(pickable) from questions').fetchone()[0])
