import sys, json
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    o = c.execute("select options, analysis from questions where id=179443").fetchone()
    op = json.loads(o[0] or "[]")
    d = op[3]
    pos = d.find("[思路点拨]")
    print("D 长", len(d), "pos", pos)
    print("新 D:", repr(d[:pos].rstrip()))
    cut = d[:pos].rstrip()
    moved = d[pos:].strip()
    op2 = op[:3] + [cut]
    an = (o[1] or "").strip()
    nan = (an + "\n" + moved).strip() if an else moved
    c.execute("create table if not exists _q7md_bak as select * from questions where 0")
    c.execute("insert into _q7md_bak select * from questions where id=179443 and id not in (select id from _q7md_bak)")
    c.execute("update questions set options=?, analysis=? where id=179443", (json.dumps(op2, ensure_ascii=False), nan))
    c.commit()
    print("已修，解析字数", len(nan))
    print("残留 思路点拨:", c.execute("select count(*) from questions where pickable=1 and options like '%思路点拨%'").fetchone()[0])
