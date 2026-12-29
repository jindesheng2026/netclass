# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
print("DB",os.path.exists(config.DB_PATH),config.DB_PATH)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
# 找含“长答案/塌缩/答案塌”的 reason
reasons=db.execute("""SELECT txt_reason,COUNT(*) c FROM questions WHERE txt_bad=1 GROUP BY txt_reason ORDER BY c DESC""").fetchall()
for r,c in reasons:
    if any(k in (r or '') for k in ['长答案','塌缩','答案塌','长文','答案压缩']):
        print(c,repr(r))
print("---- 全部坏标签 Top ----")
for r,c in reasons[:30]: print(c,repr(r))
db.close()
