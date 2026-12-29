import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
stem="""计算：
（1）(−1)²×|1/2−5/2|+3⁻¹−(π−3.14)⁰+(3/2)⁻²；
（2）（12a³-6a²-3a）÷3a+（2a-1）²．"""
ans="""（1）16/9
（2）8a²-6a"""
ana="""（1）根据负整数指数幂的意义、零指数幂的意义以及实数的运算法则即可求得答案
（2）根据整式的运算法则即可求出答案
【小问 1 详解】
解：原式=1×2+1/3−1+4/9=16/9
【小问 2 详解】
解：原式=4a²−2a−1+4a²−4a+1=8a²−6a
本题考查整式的运算，解题的关键是熟练掌握运用整式的运算法则．"""
c.execute("update questions set stem=?,answer=?,analysis=? where id=1227974",(stem,ans,ana))
c.commit()
print("已重建 #1227974")
print(c.execute("select stem,answer,has_answer from questions where id=1227974").fetchone()[2])
