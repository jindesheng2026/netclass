# -*- coding: utf-8 -*-
import sqlite3, os, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.execute('PRAGMA busy_timeout=300000')
q = ("select count(*) from questions where instr(stem,'_x²_')>0 or instr(stem,'_x³_')>0 "
     "or instr(options,'_x²_')>0 or instr(answer,'_x²_')>0 or instr(analysis,'_x²_')>0")
print('残留 x²/x³ 引用题', c.execute(q).fetchone()[0])
print('备份表', c.execute('select count(*) from _imgname_sup_bak').fetchone()[0])
print('在池', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
IMG = re.compile(u'p\\d+_x\\d_[\\d_]+\\.png')
# 抽 20 条修过的，检查引用文件是否都在
rows = c.execute("select id,resource_id,stem from questions where id in "
                 "(select qid from _imgname_sup_bak limit 20)").fetchall()
miss = 0
for qid, rid, stem in rows:
    for f in IMG.findall(stem or u''):
        if not os.path.exists(os.path.join(r'E:\jin\netclass\data\media', str(rid), f)):
            miss += 1
            print('  缺', rid, f)
print('抽 20 题，引用文件缺失', miss)
