# -*- coding: utf-8 -*-
import os,sqlite3,glob,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH)
ids=[144464,152938,153600,1571168,1571427,1571468]
for qid in ids:
    r=c.execute('SELECT id,path,name FROM resources WHERE id=(SELECT resource_id FROM questions WHERE id=?)',(qid,)).fetchone()
    rid,path,name=r
    ex=os.path.exists(path)
    size=os.path.getsize(path) if ex else 0
    d=os.path.dirname(path)
    # 同目录同名 PDF
    base=os.path.splitext(name)[0]
    pdfs=glob.glob(os.path.join(d,base+'*.pdf')) if os.path.isdir(d) else []
    print('='*70)
    print('qid',qid,'rid',rid,'.doc存在',ex,'size',size)
    print('  dir',d)
    print('  PDF同名:',pdfs if pdfs else '无')
c.close()
