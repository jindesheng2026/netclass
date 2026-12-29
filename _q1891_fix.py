# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
STEM='''（2021·黑龙江大庆·中考真题）如图，抛物线 y = ax² + bx + c 与 x 轴交于除原点 O 和点 A，且其顶点 B 关于 x 轴的对称点坐标为(2,1)．【IMG:p734465_p20_1.png】
（1）求抛物线的函数表达式；
（2）抛物线的对称轴上存在定点 F，使得抛物线 y = ax² + bx + c 上的任意一点 G 到定点 F 的距离与点 G 到直线 y = −2 的距离总相等．
①证明上述结论并求出点 F 的坐标；
②过点 F 的直线 l 与抛物线 y = ax² + bx + c 交于 M, N 两点．证明：当直线 l 绕点 F 旋转时，1/MF + 1/NF 是定值，并求出该定值；
（3）点 C(3,m) 是该抛物线上的一点，在 x 轴，y 轴上分别找点 P, Q，使四边形 PQBC 周长最小，直接写出 P, Q 的坐标．'''
ANS='（1）y = 1/4 x² − x；（2）F(2,0)；1/MF + 1/NF = 1，证明见解析；（3）P(6/7, 0)，Q(0, −3/10)'
ANL='''（1）先求出顶点 B 的坐标为(2,−1)，再设抛物线的解析式为 y = a(x−2)² − 1，根据抛物线过原点，即可求出其解析式；
（2）①设点 F 坐标为(2,b)，点 G 坐标为(a, 1/4 a² − a)，利用两点间距离公式，结合题目已知列出等量关系；②设直线 l 的解析式为 y = k(x−2)，直线 l 与抛物线交于点 M, N，直线方程与抛物线联立得出 y_M + y_N = 4k²，y_M·y_N = −4k²，再结合①的结论，分别表示出 MF, NF 的值，即可求解；
（3）先求出点 C 的坐标，分别作点 C 关于 x 轴的对称点 C′，点 B 关于 y 轴的对称点 B′，连接 B′C′，交 x 轴于点 P，交 y 轴于点 Q，则点 P, Q 即为所求．
【详解】
解：（1）∵点 B 关于 x 轴对称点的坐标为(2,1)
∴点 B 的坐标为(2,−1)
设抛物线的解析式为 y = a(x−2)² − 1
∵抛物线过原点
∴0 = a(0−2)² − 1
解得 a = 1/4
∴抛物线解析式为：y = 1/4 (x−2)² − 1，即 y = 1/4 x² − x
（2）①设点 F 坐标为(2,b)，点 G 坐标为(a, 1/4 a² − a)
由题意可得：(a−2)² + (1/4 a² − a − b)² = 1/4 a² − a + 2
整理得：b(a²/2 − 2a − b) = 0
∴b = 0
∴点 F 的坐标为(2,0)
②设直线 l 的解析式为 y = k(x−2)，直线 l 与抛物线交于点 M, N
联立 y = 1/4 x² − x 与 y = k(x−2)，
∴y = 1/4 [(y+2k)/k]² − (y+2k)/k
整理得：y² − 4k²y − 4k² = 0
∴y_M + y_N = 4k²，y_M·y_N = −4k²
由①得 MF = y_M + 2，NF = y_N + 2
∴1/MF + 1/NF = 1/(y_M + 2) + 1/(y_N + 2)
整理得：1/MF + 1/NF = (y_M + y_N + 4)/[y_M·y_N + 2(y_M + y_N) + 4]
∴1/MF + 1/NF = (4k² + 4)/(4k² + 4) = 1
（3）∵点 C(3,m)在抛物线 y = 1/4 x² − x 上，
∴m = 1/4 × 9 − 3 = −3/4
∴C(3, −3/4)
如图：作点 C 关于 x 轴的对称点 C′，点 B 关于 y 轴的对称点 B′
则点 C′(3, 3/4)，点 B′(−2,−1)，连接 B′C′，交 x 轴于点 P，交 y 轴于点 Q，则此时四边形 PQBC 周长最小
设直线 B′C′ 的解析式为 y = kx + b
−2k + b = −1，3k + b = 3/4
解得 k = 7/20，b = −3/10
∴直线 B′C′ 的解析式为 y = 7/20 x − 3/10
∴点 P 坐标为(6/7, 0)，点 Q 坐标为(0, −3/10)
【点睛】本题考查了待定系数法求抛物线解析式，点到直线的距离，两点间距离公式，以及线段最值问题，以及点的对称问题，综合性较强．'''
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("create table if not exists _q1891_bak as select * from questions where 0")
    c.execute("delete from _q1891_bak")
    c.execute("insert into _q1891_bak select * from questions where id=1891908")
    c.execute("update questions set stem=?,answer=?,analysis=? where id=1891908",[STEM,ANS,ANL])
    c.commit()
    s,a,l=c.execute("select stem,answer,analysis from questions where id=1891908").fetchone()
    print('STEM 尾:',s[-120:])
    print('ANS:',a)
    print('ANL LEN:',len(l))
    print('备份:',c.execute("select count(*) from _q1891_bak").fetchone()[0])
rows=[(1891908,'stem','(2)②「1/MF + 1/NF」分式拼回；ax2→ax² 2处；补上丢失的 (3) 整问'),
      (1891908,'answer','分式与坐标拍平：y=1/4 x²−x、F(2,0)、1/MF+1/NF=1、P(6/7,0)、Q(0,−3/10)'),
      (1891908,'analysis','整段重建 1436→1490字：分式全拍平、方程组规整、删页脚「3）将军遛马」与跨题图')]
p=r'E:\jin\netclass\data\export\1891908_修复_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','字段','改动']); w.writerows(rows)
print('台账',len(rows))
