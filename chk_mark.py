# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
# 看当前 1648094 的标记字段
r=db.execute('SELECT id,txt_bad,txt_reason,cond_bad,cond_reason FROM questions WHERE id=1648094').fetchone()
print('1648094:',r)
# 抽样有 txt_reason 非空的在池题看取值分布
for r in db.execute("SELECT txt_bad,txt_reason,COUNT(*) FROM questions WHERE txt_reason IS NOT NULL AND txt_reason<>'' GROUP BY txt_bad,txt_reason ORDER BY 3 DESC LIMIT 15"):
    print(r)
db.close()
