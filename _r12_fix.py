import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db
STEM="请看下面的问题：把 x^4+4 分解因式．\n分析：这个二项式既无公因式可提，也不能直接利用公式，怎么办呢？19 世纪的法国数学家苏菲•热门抓住了该式只有两项，而且属于平方和 (x^2)^2+2^2 的形式，要使用公式就必须添一项 4x^2，随即将此项 4x^2 减去，即可得 x^4+4 = x^4+4x^2+4-4x^2 = (x^2+2)^2-4x^2 = (x^2+2)^2-(2x)^2 = (x^2+2x+2)(x^2-2x+2)．人们为了纪念苏菲•热门给出这一解法，就把它叫做“热门定理”．请你依照苏菲•热门的做法，将下列各式因式分解：\n（1）x^4+64　（2）x^4+4y^4　（3）x^2-2ax-b^2+2ab．"
ANL="（1）根据苏菲•热门的做法，将原式配上 16x^2 后，根据完全平方公式和平方差公式即可进行因式分解；\n（2）根据苏菲•热门的做法，将原式配上 4x^2y^2 后，根据完全平方公式和平方差公式即可进行因式分解；\n（3）先分组，再利用提公因式法因式分解．\n解：（1）原式 = x^4+16x^2+64-16x^2 = (x^2+8)^2-(4x)^2 = (x^2+4x+8)(x^2-4x+8)；\n（2）原式 = x^4+4y^4+4x^2y^2-4x^2y^2 = (x^2+2y^2)^2-(2xy)^2 = (x^2+2y^2+2xy)(x^2+2y^2-2xy)；\n（3）原式 = (x^2-b^2)+(-2ax+2ab) = (x+b)(x-b)-2a(x-b) = (x-b)(x+b-2a)．\n本题考查了添项法凑公式因式分解、用公式法因式分解、分组分解法，掌握因式分解的方法是解题的关键．"
ANS="（1）(x^2+4x+8)(x^2-4x+8)；（2）(x^2+2y^2+2xy)(x^2+2y^2-2xy)；（3）(x-b)(x+b-2a)"
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("drop table if exists _q1846806_bak")
    conn.execute("create table _q1846806_bak as select * from questions where id=1846806")
    conn.execute("update questions set stem=?,analysis=?,answer=? where id=1846806",(STEM,ANL,ANS,))
    conn.commit()
    r=db.q1("select stem,answer,analysis from questions where id=1846806")
print("stem len",len(r["stem"]),"| ans",r["answer"])
print(r["stem"][:120]); print("..."); print(r["analysis"][:100])
