import sys,subprocess; sys.path.insert(0,r"E:\jin\netclass")
import db, golden
PY=r"C:\Users\Lenovo\AppData\Local\Programs\Python\Python313\python.exe"

# 挑一道与真值无关的题
q=db.q1("select id,resource_id,stem from questions where pickable=1 and id not in (select qid from golden_truth) order by id limit 1")
qid,rid,stem=q["id"],q["resource_id"],q["stem"]
print("扰动目标(非真值): #%s 卷%s"%(qid,rid))
try:
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        c.execute("UPDATE questions SET stem=stem||'x' WHERE id=?",(qid,)); c.commit()
    r=subprocess.run([PY,"golden.py","check"],capture_output=True,text=True)
    print("【注入1字符后】退出码=%s"%r.returncode)
    print([l for l in r.stdout.splitlines() if "基线校验" in l][0])
    print([l for l in r.stdout.splitlines() if "真值校验" in l][0])
finally:
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        c.execute("UPDATE questions SET stem=? WHERE id=?",(stem,qid)); c.commit()
    print("已还原")

# 真值题扰动
t=db.q1("select qid,rid,answer from golden_truth where qid=2100421")
try:
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        c.execute("UPDATE questions SET answer=answer||' ' WHERE id=?",(t["qid"],)); c.commit()
    r=subprocess.run([PY,"golden.py","check"],capture_output=True,text=True)
    print("【真值题改答案后】退出码=%s"%r.returncode)
    for l in r.stdout.splitlines():
        if "真值校验" in l or "2100421" in l or "结论" in l: print("  "+l.strip())
finally:
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        c.execute("UPDATE questions SET answer=? WHERE id=?",(t["answer"],t["qid"])); c.commit()
    print("已还原")

r=subprocess.run([PY,"golden.py","check"],capture_output=True,text=True)
print("【全部还原后】退出码=%s  %s"%(r.returncode,[l for l in r.stdout.splitlines() if "结论" in l]))
