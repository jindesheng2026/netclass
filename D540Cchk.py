# -*- coding: utf-8 -*-
import os,sys,sqlite3,json,glob,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
bk=sorted(glob.glob(os.path.join(config.DATA_DIR,'backup','d540_cstrip_*')))[-1]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
bad=[]; n=0
for f in glob.glob(os.path.join(bk,'*.json')):
    old=json.load(open(f,encoding='utf-8')); q=old['id']; n+=1
    r=db.execute("SELECT stem,analysis,answer FROM questions WHERE id=?",(q,)).fetchone()
    stem,ana,ans=r
    if '【答案】' in stem or '【分析】' in stem or '【详解】' in stem: bad.append((q,'标签残留'))
    if not (ana or '').strip(): bad.append((q,'ana空'))
    if (ans or '')!=(old['answer'] or ''): bad.append((q,'answer变'))
    if len(stem)<6: bad.append((q,'stem过短'))
print('校验条数',n,'异常',len(bad),bad)
db.close()
