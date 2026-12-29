# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG_OK=re.compile(r'【IMG:([^】\n]{1,160})】')
HEAD=re.compile(r'【IMG:([^】\n]{0,160})')
# 残留挂标
res=con.execute("SELECT qid,rid,detail FROM quality_flags WHERE flag='img_head_unfixed' AND active=1").fetchall()
print("img_head_unfixed active:",len(res))
# 从 bak 取闭合题
bak=con.execute("SELECT id,rid,analysis FROM _d518_bak WHERE flag='d520g_imghead'").fetchall()
print("备份闭合:",len(bak))
random.seed(97); bad=0
for b in random.sample(bak,min(10,len(bak))):
    cur=con.execute("SELECT analysis FROM questions WHERE id=?",(b["id"],)).fetchone()
    an=cur["analysis"] or ""
    remain=len(HEAD.findall(an))-len(IMG_OK.findall(an))
    miss=[fn for fn in IMG_OK.findall(an) if not os.path.exists(os.path.join(MED,str(b["rid"]),fn))]
    ok = remain==0 and not miss and an!=b["analysis"]
    if not ok: bad+=1
    print("#%d 断头残留:%d 缺图:%d 已改:%s"%(b["id"],remain,len(miss),an!=b["analysis"]))
print("终核不合格:",bad)
con.close()
