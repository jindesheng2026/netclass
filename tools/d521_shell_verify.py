# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IDS=[738558,1563824,2232828,319522,599208,600514,605429,615261,616277,174478,174520,284819,291544,337084,453915,606003,200736,223126,291011,291545,291546,291547,291548,337441,605271,1546579]
out=0;keep=0
for i in IDS:
    r=con.execute("SELECT id,pickable,answer FROM questions WHERE id=?",(i,)).fetchone()
    f=con.execute("SELECT flag,sev FROM quality_flags WHERE qid=? AND flag='stem_pure_shell' AND active=1",(i,)).fetchone()
    tag="池外" if r["pickable"]==0 else "在池"
    if r["pickable"]==0: out+=1
    else: keep+=1
    print(" #%d %s 标=%s sev=%s"%(i,tag,f["flag"] if f else "无",f["sev"] if f else "-"))
print("池外",out," 在池",keep)
con.close()
