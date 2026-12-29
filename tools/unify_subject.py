import sqlite3
c=sqlite3.connect("data/app.db",timeout=90)
c.execute("PRAGMA journal_mode=WAL")
print("=== 改前各表「政治」卷数 ===")
for t in ('resources','exams','plans','homework','paper_drafts'):
    n=c.execute("select count(*) from %s where subject='政治'"%t).fetchone()[0]
    print("  %-13s %d" % (t,n))
print("\n=== 执行替换 政治 → 道法 ===")
for t in ('resources','exams','plans','homework','paper_drafts'):
    cur=c.execute("update %s set subject='道法' where subject='政治'"%t)
    print("  %-13s 更新 %d 行" % (t,cur.rowcount))
# users.subjects 逗号列表：删掉「政治」，保留「道法」
fixed=0
for uid,subs in c.execute("select id,subjects from users where subjects like '%政治%'").fetchall():
    parts=[s for s in (subs or '').split(',') if s]
    new=[s for s in parts if s!='政治']
    if '道法' not in new: new.append('道法')
    seen=[]; 
    for s in new:
        if s not in seen: seen.append(s)
    c.execute("update users set subjects=? where id=?",(','.join(seen),uid)); fixed+=1
print("  users 账号字段修正 %d 个" % fixed)
c.commit()
print("\n=== 改后核对 ===")
for t in ('resources','exams','plans','homework','paper_drafts'):
    z=c.execute("select count(*) from %s where subject='政治'"%t).fetchone()[0]
    d=c.execute("select count(*) from %s where subject='道法'"%t).fetchone()[0]
    print("  %-13s 政治=%d  道法=%d" % (t,z,d))
print("\n  道法按学段:", dict(c.execute("select stage,count(*) from resources where subject='道法' group by 1").fetchall()))
print("  学科总分布:")
for s,n in c.execute("select subject,count(*) from resources group by 1 order by 2 desc"):
    print("     %-8s %6d" % (s or '(空)',n))
c.close()
