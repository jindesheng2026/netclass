# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, struct, zipfile, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
TMP=os.path.join(config.DATA_DIR,'_audit_media','d26r_repro'); os.makedirs(TMP,exist_ok=True)
for rid in (11932,11933,12566,12606):
    rp=db.execute("SELECT path FROM resources WHERE id=?",(rid,)).fetchone()
    tmp=os.path.join(TMP,str(rid)); os.makedirs(tmp,exist_ok=True)
    for f in os.listdir(tmp): os.remove(os.path.join(tmp,f))
    lines,images=textkit.extract_text_lines(rp[0],tmp,'p%d'%rid)
    textkit.convert_wmf_to_png(tmp)
    print("="*60,f"rid={rid} 重抽行={len(lines)} 图={len(images)}")
    for f in sorted(os.listdir(tmp)):
        b=open(os.path.join(tmp,f),'rb').read()
        if b[:8]==b'\x89PNG\r\n\x1a\n': d=struct.unpack('>II',b[16:24])
        elif b[:3]==b'\xff\xd8\xff': d='jpg'
        elif b[:4]==b'\xd7\xcd\xc6\x9a': d='wmf'
        else: d='?'
        print("  ",f,d,len(b))
db.close()
