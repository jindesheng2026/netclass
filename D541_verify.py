# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
q=c.execute("SELECT id,stem,answer,analysis,images,has_answer FROM questions WHERE id=1957751").fetchone()
print('#1957751')
print(' STEM:',q['stem'])
print(' ANSWER:',repr(q['answer']))
print(' ANA:',q['analysis'])
print(' IMGS:',q['images'])
c.close()
# 白名单核对
import re
src=open(os.path.join(ROOT,'app.py'),encoding='utf-8').read()
m=re.search(r'_FIG_FORCE\s*=\s*\{[^}]*\}',src)
print('白名单:',m.group(0) if m else '未找到')
