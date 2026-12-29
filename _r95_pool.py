# -*- coding: utf-8 -*-
"""D449 A档回池：4道核实健全题解除 opts_bad、清 reason、按规则放行 pickable。
事务内先读旧值落 _r95_bak 备份，再 update；失败整体回滚。"""
import sqlite3, sys, os, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import pick_rules
DB=os.path.join(ROOT,"data","app.db")

POOL=["1247533","1036556","1927497","2102431"]
TS=datetime.datetime.now().isoformat(timespec="seconds")

con=sqlite3.connect(DB, timeout=120000); con.execute("PRAGMA busy_timeout=900000")
cur=con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS _r95_bak(
  id TEXT, field TEXT, old TEXT, new TEXT, ts TEXT)""")

cond=pick_rules.cond("q","r.subject")
# 改库前 opts_bad 仍为 1，预检时旁路这条坏标记（与 rule2 口径一致）；其余规则照旧
cond_check=" AND ".join(x for x in cond.split(" AND ") if "opts_bad" not in x)
# 资源级放行条件（与 build_pickable 后段一致）
res_ok=("COALESCE(r.internal_only,0)=0 AND COALESCE(trim(r.dup_of),'')='' "
        "AND NOT EXISTS (SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)")

try:
    con.execute("BEGIN")
    for i in POOL:
        r=cur.execute("""SELECT q.opts_bad,q.txt_reason,q.pickable,q.resource_id,r.internal_only,
            r.dup_of FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
        old_opts=r[0]; old_reason=r[1] or ""; old_pick=r[2]
        # 规则放行复核（含资源级）
        ok=cur.execute("""SELECT (CASE WHEN (%s) AND (%s) THEN 1 ELSE 0 END)
            FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=?"""%(cond_check,res_ok),(i,)).fetchone()[0]
        if not ok:
            raise SystemExit(f"#{i} 规则未放行，中止")
        # 落备份
        for fld,old,new in [("opts_bad",str(old_opts),"0"),
                            ("txt_reason",old_reason,""),
                            ("pickable",str(old_pick),"1")]:
            cur.execute("INSERT INTO _r95_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",
                        (i,fld,old,new,TS))
        cur.execute("UPDATE questions SET opts_bad=0, txt_reason='', pickable=1 WHERE id=?",(i,))
        print(f"#{i} 备份+回池: opts {old_opts}->0, reason->空, pick {old_pick}->1")
    con.commit()
    print("已提交")
except SystemExit as e:
    con.rollback(); print("中止回滚:",e)
except Exception as e:
    con.rollback(); print("异常回滚:",repr(e))
con.close()
