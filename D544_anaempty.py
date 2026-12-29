# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
# 全库在池 fill/solve：有答案但解析空 的量级
for qt in ['fill','solve','choice']:
    r=db.execute("SELECT count(*) c FROM questions WHERE pickable=1 AND qtype=? AND has_answer=1 AND (analysis IS NULL OR analysis='')",(qt,)).fetchone()[0]
    t=db.execute("SELECT count(*) c FROM questions WHERE pickable=1 AND qtype=? AND has_answer=1",(qt,)).fetchone()[0]
    print(qt,'在池有答',t,'其中解析空',r)
# 本卷 274/276 解析空但有答案 的全库同类是否常见
db.close()
