# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, datetime
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media"); DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
HEAD=re.compile(u"【IMG:([^】\s]+)(?!】)")
CLOSE=re.compile(u"【IMG:([^】]*)】")
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
ids=[2123933,2123934,2126443,2123937,2171544]
fixed=[]
for i in ids:
    r=con.execute("SELECT id,resource_id,options FROM questions WHERE id=?",(i,)).fetchone()
    opts=json.loads(r["options"])
    new=[]; ok=True
    for o in opts:
        def repl(m):
            fn=m.group(1)
            if not os.path.exists(os.path.join(MED,str(r["resource_id"]),fn)):
                return m.group(0)
            return u"【IMG:%s】"%fn
        no_head=set(HEAD.findall(o))-set(CLOSE.findall(o))
        if no_head:
            o2=HEAD.sub(lambda m: repl(m), o)
            # 落地核验
            for fn in CLOSE.findall(o2):
                if not os.path.exists(os.path.join(MED,str(r["resource_id"]),fn)): ok=False
            new.append(o2)
        else:
            new.append(o)
    if new!=opts:
        fixed.append((r,opts,new,ok))
for r,opts,new,ok in fixed:
    print("#%d 落地=%s"%(r["id"],ok))
    for a,b in zip(opts,new):
        if a!=b: print("   -%s -> %s"%(repr(a),repr(b)))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r,opts,new,ok in fixed:
        if not ok: continue
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["resource_id"],None,None,None,"opt_img_close",tn))
        con.execute("UPDATE questions SET options=? WHERE id=?",(json.dumps(new,ensure_ascii=False),r["id"]))
    con.commit()
    print("已补闭合",len([x for x in fixed if x[3]]))
con.close()
