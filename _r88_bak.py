# -*- coding: utf-8 -*-
import sqlite3, os, datetime
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
c.execute("""CREATE TABLE IF NOT EXISTS _r88_bak(
  id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

stem=("自学下面材料后，解答问题．\n"
"分母中含有未知数的不等式叫分式不等式．如：(x-2)/(x+1) > 0；(2x+3)/(x-1) < 0 等．那么如何求出它们的解集呢？\n"
"根据我们学过的有理数除法法则可知：两数相除，同号得正，异号得负．其字母表达式为：若 a>0，b>0，则 a/b > 0；若 a<0，b<0，则 a/b > 0；若 a>0，b<0，则 a/b < 0；若 a<0，b>0，则 a/b < 0．\n"
"（1）反之：若 a/b > 0，则 {a>0，b>0} 或 {a<0，b<0}；若 a/b < 0，则______或______．\n"
"（2）根据上述规律，求不等式 (x-2)/(x+1) > 0 的解集．\n"
"（3）直接写出分式不等式 (x²+1)/(x-3) > (x²+1)/(3x-2) 的解集______．")

ans=("（1）{a>0，b<0} 或 {a<0，b>0}；（2）x>2 或 x<−1；（3）x>3 或 −(1)/(2) < x < (2)/(3)")

ana=("【分析】（1）根据有理数的运算法则，两数相除，同号得正，异号得负即可解答．\n"
"（2）根据不等式大于 0 得到分子分母同号，再分类讨论即可．\n"
"（3）观察不等式后，发现分子相同且为正数，故只需要比较分母，再对分母的正负性进行分类讨论即可．\n"
"【详解】解：(1) 若 a/b < 0，则分子分母异号，故 {a>0，b<0} 或 {a<0，b>0}；故答案为：{a>0，b<0} 或 {a<0，b>0}．\n"
"(2) ∵不等式大于 0，∴分子分母同号，故有：{x-2>0，x+1>0} 或 {x-2<0，x+1<0}，解不等式组得到：x>2 或 x<−1．故答案为：x>2 或 x<−1．\n"
"(3) 由题意知，不等式的分子为 x²+1≥1 是个正数，故比较两个分母大小即可．\n"
"情况①：{x-3>0，3x-2>0} 时，即 x>3 时，x-3<3x-2，解得：x>3．\n"
"情况②：{x-3<0，3x-2<0} 时，即 x<(2)/(3) 时，x-3<3x-2，解得：−(1)/(2) < x < (2)/(3)．\n"
"情况③：{x-3>0，3x-2<0} 时，此时 x 无解．\n"
"故答案为：x>3 或 −(1)/(2) < x < (2)/(3)．")

def bak(qid,field,new):
    old=c.execute(f"SELECT {field} v FROM questions WHERE id=?",(qid,)).fetchone()['v']
    c.execute("INSERT INTO _r88_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,field,old,new,ts))
    c.execute(f"UPDATE questions SET {field}=? WHERE id=?",(new,qid))
    print("bak",qid,field,"ok")

bak(2127097,"stem",stem)
bak(2127097,"answer",ans)
bak(2127097,"analysis",ana)
c.commit(); c.close()
print("done",ts)
