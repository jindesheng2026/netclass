# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
NEW='''【分析】
（1）描点，连线，再利用待定系数法求解即可；
（2）根据图形写出点 B′ 或点 B 的坐标，再代入求解即可；
（3）先求得 A(−h−2, 8+k)，B(−h+2, 8+k)，C₁ 的顶点坐标为 P(−h, k)，再求得 C₁ 顶点距线段 AB 的距离为 |(8+k)−k| = 8，得到 C₂ 的顶点距线段 AB 的距离为 10−8 = 2，得到 C₂ 的顶点坐标为 Q(−h, 10+k) 或 Q(−h, 6+k)，再分类求解即可．
【详解】
（1）解：描点，连线，函数图象如图所示，
观察图象知，函数为二次函数，
设抛物线的解析式为 y = ax² + bx + c，
【IMG:p734497_p148_1.png】
由题意得 c = 0，4a + 2b + c = 1，16a + 4b + c = 4，
解得 a = 1/4，b = 0，c = 0，
∴y 与 x 的关系式为 y = 1/4 x²；
（2）解：方案一：①∵AB = m，CD = n，
∴D′B′ = 1/2 m，
此时点 B′ 的坐标为(1/2 m, n)；
故答案为：(1/2 m, n)；
②由题意得 (1/2 m)² a = n，
解得 a = 4n/m²，
故答案为：4n/m²；
方案二：①∵C 点坐标为(h,k)，AB = m，CD = n，
∴DB = 1/2 m，
此时点 B 的坐标为(h + 1/2 m, k + n)；
故答案为：(h + 1/2 m, k + n)；
②由题意得 k + n = a(h + 1/2 m − h)² + k，
解得 a = 4n/m²，
故答案为：4n/m²；
（3）解：根据题意 C₁ 和 C₂ 的对称轴为 x = −h，
则 A(−h−2, 8+k)，B(−h+2, 8+k)，C₁ 的顶点坐标为 P(−h, k)，
∴C₁ 顶点距线段 AB 的距离为 |(8+k)−k| = 8，
∴C₂ 顶点距线段 AB 的距离为 10−8 = 2，
∴C₂ 的顶点坐标为 Q(−h, 10+k) 或 Q(−h, 6+k)，
当 C₂ 的顶点坐标为 Q(−h, 10+k) 时，y₂ = a(x+h)² + 10 + k，
将 A(−h−2, 8+k) 代入得 4a + 10 + k = 8 + k，解得 a = −1/2；
当 C₂ 的顶点坐标为 Q(−h, 6+k) 时，y₂ = a(x+h)² + 6 + k，
将 A(−h−2, 8+k) 代入得 4a + 6 + k = 8 + k，解得 a = 1/2；
综上，a 的值为 1/2 或 −1/2．
【点睛】本题主要考查二次函数的综合应用，抛物线的平移等，理解题意，综合运用这些知识点是解题关键．'''
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("update questions set analysis=? where id=2185047",[NEW])
    c.commit()
    al=c.execute("select analysis from questions where id=2185047").fetchone()[0]
    print('LEN',len(al))
    print(al[:120].replace('\n','|'),'……')
    print(al[-120:].replace('\n','|'))
    print('备份条数',c.execute("select count(*) from _q2185_bak").fetchone()[0])
    print('池量',c.execute("select count(*) from questions where pickable=1").fetchone()[0])
