# -*- coding: utf-8 -*-
"""§156 解析错误 15 题（第三批）重建
用法 python _q15_fix.py / --apply
"""
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_q15_bak'

NEW = {}

# 1) #1289639 答案值混入题干 + 解析字段顺序颠倒
NEW[1289639] = {
 'stem': (u'如图，长方体的底面边长分别为 1cm 和 3cm，高为 6cm．如果用一根细线从点 A 开始经过 4 个'
          u'侧面缠绕一圈到达点 B，那么所用细线最短需要 ________ cm．'),
 'analysis': (u'【分析】要求所用细线的最短距离，需将长方体的侧面展开，进而根据“两点之间线段最短”得出结果．\n'
              u'【解答】解：将长方体展开，连接 A、B′，\n'
              u'∵AA′＝1+3+1+3＝8（cm），A′B′＝6cm，\n'
              u'根据两点之间线段最短，AB′＝√((8)^(2)+(6)^(2))＝10cm．\n'
              u'故答案为：10．\n'
              u'【点评】考查了平面展开﹣最短路径问题，本题就是把长方体的侧面展开“化立体为平面”，用勾股定理解决．'),
}

# 2) #1947828 stem 缺【解决问题】与 (1)(2)
NEW[1947828] = {
 'stem': (u'17．【阅读材料】\n'
          u'我们知道，多项式 a²+2ab+b² 可以因式分解为 (a+b)²．当一个二次三项式（如 a²+6a+8）不是完全'
          u'平方式时，我们可以采用下面的方法进行因式分解：\n'
          u'a²+6a+8=(a²+6a+9)-9+8\n'
          u'=(a+3)²-1\n'
          u'=[(a+3)+1][(a+3)-1]\n'
          u'=(a+4)(a+2)．\n\n'
          u'【解决问题】请仿照上面的方法，完成下列试题：\n'
          u'(1)填空：\n'
          u'a²-2a-3=(a²-2a+____①____)-____②____-3\n'
          u'=(a-1)²-4=[(a-1)+2][(a-1)-2]\n'
          u'=(a+1)(a-3)．\n\n'
          u'a²-6a+5=a²-6a+____③____-____④____+5=(a-3)²-4=(a-1)(a-5)．\n\n'
          u'(2)将下列各式因式分解：\n'
          u'①a²-4a+3=________________________；\n'
          u'②x²-2nx+n²-4．'),
}

# 3) #1280969 不等式组被拍平
NEW[1280969] = {
 'stem': u'不等式组{x≤1，x+3>1}的所有整数解的和是 ________．',
 'analysis': (u'先求出不等式组的解集，再求出不等式组的整数解即可．\n'
              u'解：{x≤1①，x+3>1②}，\n'
              u'由②得：x>-2，\n'
              u'∴不等式组的解集为 -2＜x≤1，\n'
              u'则不等式组的整数解为 -1，0，1．和为 -1+0+1=0．\n'
              u'故答案为：0．\n'
              u'本题考查了解一元一次不等式组，一元一次不等式组的整数解，能求出不等式组的解集是解题的关键．'),
}

# 4) #1960343 题干缺小题 / 答案与解析全是别题
NEW[1960343] = {
 'stem': (u'已知 a 是方程 x²-2020x+1＝0 的一个根．求：\n'
          u'（1）2a²-4040a-3 的值；\n'
          u'（2）代数式 a²-2019a+(2020)/(a²+1) 的值．'),
 'answer': u'（1）-5；（2）2019．',
 'analysis': (u'【分析】（1）根据一元二次方程的解的定义得到 a²-2020a+1＝0，则 a²＝2020a-1，然后把 a²＝2020a-1 代入原式即可求解；\n'
              u'（2）可化简得原式＝a+1/a-1，然后通分后再次代入后化简即可．\n'
              u'【解答】解：（1）∵a 是方程 x²-2020x+1＝0 的一个根，\n'
              u'∴a²＝2020a-1，\n'
              u'∴2a²-4040a-3＝2(2020a-1)-4040a-3＝4040a-2-4040a-3＝-5；\n'
              u'（2）原式＝2020a-1-2019a+(2020)/(2020a-1+1)＝a+1/a-1＝(a²+1)/a-1＝(2020a-1+1)/a-1＝2020-1＝2019．\n'
              u'【点评】本题考查了一元二次方程的解：能使一元二次方程左右两边相等的未知数的值是一元二次方程的解．'),
}

# 5) #1953040 上标丢失
NEW[1953040] = {
 'stem': u'已知 3×9^(m)×27^(m)=3^(21)，求 8^(m-1)÷2^(2m) 的值．',
 'analysis': (u'本题考查了幂的乘方以及同底数幂相乘，同底数幂相除，先根据 3×9^(m)×27^(m)=3^(21) 得 3^(1+2m+3m)=3^(21)，\n'
              u'即 5m+1=21，解得 m=4，然后代入 8^(m-1)÷2^(2m) 进行计算，即可作答．\n'
              u'解：∵3×9^(m)×27^(m)=3^(21)，\n'
              u'∴3×3^(2m)×3^(3m)=3^(1+2m+3m)=3^(21)\n'
              u'∴5m+1=21，\n'
              u'解得 m=4\n'
              u'∴8^(m-1)÷2^(2m)=8^(3)÷2^(8)=(2^(3))^(3)÷2^(8)=2^(9)÷2^(8)=2．'),
}

# 6) #1943345 字母被搬到行末
NEW[1943345] = {
 'stem': (u'如图，点 E，F 在线段 BC 上，△ABF 与△DCE 全等，点 B 与点 D，点 A 与点 C 是对应顶点，'
          u'AF 与 DE 交于点 M．【IMG:p737565_p3_1.png】\n'
          u'(1)表示这两个三角形全等；\n'
          u'(2)写出对应边及对应角．'),
 'analysis': (u'本题主要考查全等三角形的对应边，熟练掌握全等三角形的判定是解题的关键．\n'
              u'（1）根据题意写出全等三角形即可；\n'
              u'（2）根据全等三角形的表示找出对应边与对应角．\n'
              u'（1）解：∵点 B 与点 D，点 A 与点 C 是对应顶点，\n'
              u'∴△ABF≌△DCE；\n'
              u'（2）解：∵△ABF≌△DCE，\n'
              u'故 AB 与 DC，AF 与 DE，BF 与 CE 为对应边；∠A 与∠D，∠B 与∠C，∠AFB 与∠DEC 为对应角．'),
}

# 7) #1949044 根号丢失 + 答案乱 + 解析尾部吞板块
NEW[1949044] = {
 'stem': u'在数轴上表示 -√3 的点与表示数 3 的点之间的距离是 ________．',
 'answer': u'3+√3',
 'analysis': (u'【分析】本题主要考查了数轴上两点距离计算，之间用较大的数减去较小的数即可得到答案．\n'
              u'【详解】解：在数轴上表示 -√3 的点与表示 3 的点之间的距离是 3-(-√3)=3+√3，\n'
              u'故答案为：3+√3．'),
}

# 8) #1286138 分式成图 / 答案填了题干 / 解析为空
NEW[1286138] = {
 'stem': u'（3 分）要使分式 (m-3)/(m+3) 的值为 0，则 m＝ ________．',
 'answer': u'3',
 'analysis': (u'由分式的值为 0 的条件得：m-3＝0 且 m+3≠0，\n'
              u'解得 m＝3．\n'
              u'故答案为：3．'),
 'images': '[]',
}

# 9) #1948501 上标丢 + 答案/解析是别题
NEW[1948501] = {
 'stem': u'已知 3^(2n+1)÷3^(4)=3^(n)+3^(n)+3^(n)，则 n 的值为 ________．',
 'answer': u'4',
 'analysis': (u'解：∵3^(2n+1)÷3^(4)=3^(2n-3)，3^(n)+3^(n)+3^(n)=3×3^(n)=3^(n+1)，\n'
              u'∴2n-3=n+1，\n'
              u'解得 n=4．\n'
              u'故答案为：4．'),
}

# 10) #2144907 上标丢失
NEW[2144907] = {
 'stem': u'若 x-y＝2，x²+y²＝4，则 x^(2020)+y^(2020)＝（　　）',
 'options': json.dumps([u'4', u'2020^(2)', u'2^(2020)', u'4^(2020)'], ensure_ascii=False),
 'analysis': (u'将等式两边同时平方，利用完全平方公式可得到：x²-2xy+y²＝4，因为 x²+y²＝4，所以 2xy＝0，即可解决问题．\n'
              u'∵x-y＝2\n'
              u'∴(x-y)²＝4，即 x²-2xy+y²＝4\n'
              u'又∵x²+y²＝4\n'
              u'∴2xy＝0，则 x＝0 或 y＝0\n'
              u'∴x^(2020)+y^(2020)＝0+(-2)^(2020)＝2^(2020)\n'
              u'或 x^(2020)+y^(2020)＝2^(2020)+0＝2^(2020)\n'
              u'故选：C．\n'
              u'本题考查了完全平方公式，得到 xy＝0 是解题的关键．'),
}

# 11) #2110183 选项上标丢 + 分式成图
NEW[2110183] = {
 'options': json.dumps([u'2x-3xy-1 是三次三项式', u'-2^(2)xab^(2) 的次数是 6',
                        u'-2/3πxy² 的系数是 -2/3', u'2x²-3 的常数项是 -3'], ensure_ascii=False),
 'analysis': (u'依据多项式的概念以及单项式的概念进行判断，即可得出结论．\n'
              u'A．2x-3xy-1 是二次三项式，故本选项错误；\n'
              u'B．-2^(2)xab^(2) 的次数是 4，故本选项错误；\n'
              u'C．-2/3πxy² 的系数是 -2/3π，故本选项错误；\n'
              u'D．2x²-3 的常数项是 -3，故本选项正确；\n'
              u'故选：D．\n'
              u'本题主要考查了多项式的概念以及单项式的概念，单项式中的数字因数叫做单项式的系数，一个单项式中所有字母的指数的和叫做单项式的次数．'),
 'images': '[]',
}

# 12) #1875654 解析尾部吞下一节
NEW[1875654] = {
 'analysis': u'解：当 a-1≠0 时，解得：a≠1，\n（a-1)⁰＝1．',
}

# 13) #1876816 上标丢 + 解析尾部吞下一节
NEW[1876816] = {
 'stem': u'已知 a³＝m，a⁵＝n，试用含 m，n 的式子表示 2a⁸．',
 'analysis': (u'由公式 a^(m)×a^(n)=a^(m+n)，进行逆用即可求解．\n'
              u'解：2a^(8)=2a^(5)×a^(3)\n'
              u'=2mn；\n'
              u'本题考查了同底数幂的乘法的逆用，理解公式是解题的关键．'),
}

OUT_IDS = [(1947569, u'answer 与 analysis 都是「27 个 3^(m) 相加」那道题的，本题题干自身无解析，整条错位'),
           (2257977, u'stem 只剩卷名「2 分式的运算 分层练习（解析版」，题干全丢；answer/analysis 也残缺')]

def main():
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        if APPLY:
            c.execute('create table if not exists %s as select * from questions where 0' % BAK)

        for qid, fields in NEW.items():
            r = c.execute('select ' + ','.join(fields.keys()) + ' from questions where id=?', (qid,)).fetchone()
            if not r:
                print('!#%d 不存在' % qid)
                continue
            print('\n#%d' % qid)
            for i, k in enumerate(fields.keys()):
                old = r[i] or ''
                new = fields[k]
                mark = 'SAME' if old == new else 'DIFF'
                print('  %-9s [%s] len %d -> %d' % (k, mark, len(old), len(new)))
        print('\n出池：', [o[0] for o in OUT_IDS])

        if not APPLY:
            print('\n[dry] 未写库')
            return

        all_ids = list(NEW.keys()) + [o[0] for o in OUT_IDS]
        for qid in all_ids:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))
        for qid, fields in NEW.items():
            for k, v in fields.items():
                c.execute('update questions set %s=? where id=?' % k, (v, qid))
        for qid, note in OUT_IDS:
            c.execute("update questions set pickable=0, txt_bad=1, txt_reason=? where id=?", (note, qid))
        c.commit()
        print('\n[apply] 修 %d / 出池 %d / 备份 %s（%d 行）' % (
            len(NEW), len(OUT_IDS), BAK,
            c.execute('select count(*) from %s' % BAK).fetchone()[0]))
        print('池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])

if __name__ == '__main__':
    main()
