# -*- coding: utf-8 -*-
import os,subprocess,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
SOFFICE=r'C:\Program Files\LibreOffice\program\soffice.exe'
OUT=r'E:\jin\netclass\scratch\D36\docconv'
os.makedirs(OUT,exist_ok=True)
c=sqlite3.connect(config.DB_PATH)
ids=[144464,152938,1571168,1571427,1571468]
for qid in ids:
    r=c.execute('SELECT path,name FROM resources WHERE id=(SELECT resource_id FROM questions WHERE id=?)',(qid,)).fetchone()
    path,name=r
    if os.path.exists(path):
        p=subprocess.run([SOFFICE,'--headless','--convert-to','txt:Text','--outdir',OUT,path],
                         capture_output=True,text=True,timeout=180)
        print('qid',qid,'rc',p.returncode,(p.stdout or '').strip()[:60])
    else:
        print('qid',qid,'源缺失')
c.close()
print('---产物---')
for f in os.listdir(OUT): print(f, os.path.getsize(os.path.join(OUT,f)))
