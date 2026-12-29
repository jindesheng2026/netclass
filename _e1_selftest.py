import sys, os, shutil; sys.path.insert(0,r"E:\jin\netclass")
import db, ingest, engines
RID=999902
r=db.q1("select id,path,name,stage,grade,subject from resources where ext='.docx' and parse_status='parsed' and question_count between 5 and 12 and subject='数学' order by id limit 1")
print("借卷:",r["id"],r["name"][:40])
tmp=r"E:\jin\netclass\data\tmp_stale_probe.docx"
shutil.copyfile(r["path"],tmp)
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("INSERT OR REPLACE INTO resources(id,name,path,ext,size,mtime,stage,grade,subject,is_exam,parse_status,question_count)"
                 " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                 (RID,"_引擎指纹自测",tmp,".docx",os.path.getsize(tmp),0,"初中","七年级","数学",1,"pending",0))
    conn.commit()
print("-- 跑前 parser_ver:", db.q1("select parser_ver from resources where id=?",(RID,))["parser_ver"])
ret=ingest.parse_one(RID, force=True)
print("-- parse_one 返回:", {k:ret[k] for k in ("ok","status","count","answer_count") if k in ret})
print("-- 跑后 parser_ver:", db.q1("select parser_ver from resources where id=?",(RID,))["parser_ver"])
print("-- 当前指纹:", engines.fingerprint())
print("-- 一致:", db.q1("select parser_ver from resources where id=?",(RID,))["parser_ver"]==engines.fingerprint())
print("-- stale.py 判定（应为 fresh）:", not engines.is_stale(db.q1("select parser_ver from resources where id=?",(RID,))["parser_ver"]))
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    n=conn.execute("select count(*) from questions where resource_id=?",(RID,)).fetchone()[0]
    conn.execute("DELETE FROM questions WHERE resource_id=?",(RID,))
    conn.execute("DELETE FROM quality_flags WHERE rid=?",(RID,))
    conn.execute("DELETE FROM resources WHERE id=?",(RID,))
    conn.commit()
os.remove(tmp)
print("-- 清理完成，残留题数(应为0):", db.q1("select count(*) c from questions where resource_id=?",(RID,))["c"])
