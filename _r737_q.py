import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
with db.db() as conn:
    c=conn.cursor(); c.execute("PRAGMA busy_timeout=900000")
    # seq1: 拆 A-D
    r=c.execute("select stem from questions where resource_id=737469 and seq=1 and pickable=1").fetchone()
    st=r[0]
    m=re.search(r"\n(A．.*)$", st)
    if m:
        optline=m.group(1)
        opts=re.findall(r"[A-D]．\s*([^A-D]+?)(?=[A-D]．|$)", optline)
        opts=[o.strip() for o in opts]
        c.execute("update questions set stem=?, options=?, qtype='choice' where resource_id=737469 and seq=1 and pickable=1",
                  (st[:m.start()].strip(), json.dumps(opts, ensure_ascii=False)))
        print("seq1 拆选项", opts)
    # seq3: 去尾 1
    r=c.execute("select stem from questions where resource_id=737469 and seq=3 and pickable=1").fetchone()
    st2=re.sub(r"（）．\s*1$","（）．",r[0])
    c.execute("update questions set stem=? where resource_id=737469 and seq=3 and pickable=1",(st2,))
    print("seq3 ->", st2)
    # seq2/seq4 出池（题干分式抖动 + 序号重号）
    for sq in (2,4):
        c.execute("update questions set pickable=0, txt_bad=1, txt_reason=? where resource_id=737469 and seq=? and pickable=1",
                  ("整卷重解析：题干分式拍平/序号错乱，宁缺勿错出池", sq))
        print("出池 seq", sq)
    n=c.execute("select count(*) from questions where resource_id=737469 and pickable=1").fetchone()[0]
    na=c.execute("select count(*) from questions where resource_id=737469 and pickable=1 and has_answer=1").fetchone()[0]
    c.execute("update resources set question_count=?, answer_count=? where id=737469",(n,na))
    print("pickable", n, "有答案", na)
