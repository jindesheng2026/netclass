# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db

A_STEM=u'（2024·四川成都·中考真题）盒中有 x 枚黑棋和 y 枚白棋，这些棋除颜色外无其他差别．从盒中随机取出一枚棋子，如果它是黑棋的概率是 3/8 ，则 x/y 的值为 ______ ．'
A_ANS=u'3/5'
A_ANL=(u'【分析】本题考查简单的概率计算、比例性质，根据随机取出一枚棋子，它是黑棋的概率是 3/8 ，'
       u'可得 x/(x+y)＝3/8 ，进而利用比例性质求解即可．\n'
       u'【详解】解：∵随机取出一枚棋子，它是黑棋的概率是 3/8 ，\n'
       u'∴x/(x+y)＝3/8 ，则 x/y＝3/5 ，\n'
       u'故答案为：3/5 ．\n'
       u'【点睛】本题考查了概率公式与比例性质，注意 x、y 都是枚数，不能直接约成 3/8 的比例。')

B_ANS=u'（1）△ABD、△ADC、△BDC、△ABC；（2）BCD，ACB；（3）∠BAD、∠ABD、∠ADB；AB、AD、BD；（4）ABC．'
B_ANL=(u'【分析】本题考查了三角形的定义，三角形的边、内角与外角等知识．\n'
       u'【详解】解：（1）图中所有三角形：△ABD、△ADC、△BDC、△ABC；\n'
       u'（2）线段 BC 是△BCD 和△ACB 的边；\n'
       u'（3）△ABD 的 3 个内角是∠BAD、∠ABD、∠ADB，三条边是 AB、AD、BD；\n'
       u'（4）∠FAC 是△ABC 的外角．\n'
       u'故答案为：（1）△ABD、△ADC、△BDC、△ABC；（2）BCD，ACB；'
       u'（3）∠BAD、∠ABD、∠ADB；AB、AD、BD；（4）ABC．')

C_STEM=(u'如图，在方格纸中，每个小正方形的边长为 1 个单位长度，△ABC 的顶点都在格点上．\n'
        u'（1）画出△ABC 先向右平移 6 格，再向上平移 1 格所得的△A′B′C′；\n'
        u'（2）请以点 B 为坐标原点，建立平面直角坐标系（在图中画出），然后分别写出点 A′、B′、C′的坐标．\n'
        u'（3）求△ABC 的面积．\n'
        u'【IMG:p27542_x3_8_68.png】')
C_ANS=u'7'
C_ANL=(u'【分析】（1）根据平移的性质即可画出△ABC 先向右平移 6 格，再向上平移 1 格所得的△A′B′C′；\n'
       u'（2）以点 B 为坐标原点，建立平面直角坐标系，即可写出点 A′、B′、C′的坐标；\n'
       u'（3）根据网格即可求△ABC 的面积．\n'
       u'【解答】解：（1）如图，△A′B′C′即为所求；\n'
       u'（2）如图，即为建立的平面直角坐标系，点 A′、B′、C′的坐标分别为：A′（2，3）、B′（6，1）、C′（7，4）；\n'
       u'【IMG:p27542_p15_4.png】\n'
       u'（3）△ABC 的面积为：3×5﹣1/2×2×4﹣1/2×1×5﹣1/2×1×3＝7．\n'
       u'【点评】本题考查了作图﹣平移变换，解决本题的关键是掌握平移的性质．')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('insert into _q6_bak select * from questions where id=?',[1888689])
    c.execute('update questions set stem=?,answer=?,analysis=?,images=? where id=?',[A_STEM,A_ANS,A_ANL,'[]',1888689])
    c.execute('insert into _q6_bak select * from questions where id=?',[1950259])
    c.execute('update questions set answer=?,analysis=? where id=?',[B_ANS,B_ANL,1950259])
    c.execute('insert into _q6_bak select * from questions where id=?',[1291467])
    c.execute('update questions set stem=?,answer=?,analysis=?,images=? where id=?',
              [C_STEM,C_ANS,C_ANL,json.dumps(['p27542_x3_8_68.png']),1291467])
    c.commit()
    for qid in (1888689,1950259,1291467):
        r=c.execute('select stem,answer,analysis,images from questions where id=?',[qid]).fetchone()
        t=tuple(r)
        print('='*60); print(qid)
        print('STEM:',t[0]); print('ANS:',t[1]); print('ANL:',(t[2] or '')[:200]); print('IMG:',t[3])
