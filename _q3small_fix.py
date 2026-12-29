# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, r'E:\jin\netclass')
import db

STEM_2122268 = ('如图，将一个边长为1的正方形纸片分割成7个图形，图形①面积是正方形纸片面积的 1/3，'
                '图形②面积是图形①面积的2倍的 1/3，图形③面积是图形②面积的2倍的 1/3，……，'
                '图形⑥面积是图形⑤面积的2倍的 1/3，图形⑦面积是图形⑥面积的2倍．'
                '计算 1/3+2/9+4/27+…+2^(5)/3^(6) 的值为（） 【IMG:p743116_067.png】')
OPT_2122268 = ["665/729", "64/729", "179/243", "64/243"]
ANL_2122268 = (
 '根据题意可得图形①面积是 1/3，图形②面积是 1/3×2/3=2/9，图形③面积是 1/3×2×2/9=4/27，'
 '图形④面积是 1/3×2×4/27=8/81=2^(3)/3^(4)，图形⑤面积是 1/3×2×8/81=2^(4)/3^(5)，'
 '图形⑥面积是 1/3×2×2^(4)/3^(5)=2^(5)/3^(6)，图形⑦面积是 2×2^(5)/3^(6)=2^(6)/3^(6)．'
 '从而得到 1/3+2/9+4/27+…+2^(5)/3^(6) 的面积等于①②③④⑤⑥的面积之和，即可求解．\n'
 '解：根据题意得：\n'
 '图形①面积是 1/3，\n'
 '图形②面积是 1/3×2/3=2/9，\n'
 '图形③面积是 1/3×2×2/9=4/27，\n'
 '图形④面积是 1/3×2×4/27=8/81=2^(3)/3^(4)，\n'
 '图形⑤面积是 1/3×2×8/81=2^(4)/3^(5)，\n'
 '图形⑥面积是 1/3×2×2^(4)/3^(5)=2^(5)/3^(6)，\n'
 '图形⑦面积是 2×2^(5)/3^(6)=2^(6)/3^(6)．\n'
 '∴ 1/3+2/9+4/27+…+2^(5)/3^(6) 的面积等于①②③④⑤⑥的面积之和，\n'
 '∴ 1/3+2/9+4/27+…+2^(5)/3^(6)=1-2^(6)/3^(6)=665/729．\n'
 '故选：A\n'
 '本题考查了图形的变化以及有理数的混合运算，数形结合是解本题的关键，综合性较强，难度较大．')

STEM_2103216 = '计算 (1/3)^(-2) 的结果是（）'
OPT_2103216 = ["﹣9", "1/9", "1/9", "9"]
ANL_2103216 = ('根据负整数指数幂的运算法则即可得出答案．\n(1/3)^(-2)＝9；\n故选：D．\n'
               '此题考查了负整数指数幂，熟练掌握负整数指数幂的运算法则是解题的关键．')

STEM_2108527 = ('观察图形，下列说法正确的个数是() ①过点A有且只有一条直线与直线BD平行； '
                '②平面内，过点A有且只有一条直线AC 垂直于直线BD； ③线段AC 的长是点A到直线BD的距离； '
                '④线段AB 、AC 、AD 中，线段AC 最短，根据是两点之间，线段最短．\n'
                '【IMG:p742057_x2_1_90.png】')

PATCH = {
 2122268: dict(stem=STEM_2122268, options=json.dumps(OPT_2122268, ensure_ascii=False),
              analysis=ANL_2122268, images=json.dumps(["p743116_067.png"], ensure_ascii=False)),
 2103216: dict(stem=STEM_2103216, options=json.dumps(OPT_2103216, ensure_ascii=False),
              analysis=ANL_2103216, images='[]'),
 2108527: dict(stem=STEM_2108527),
}

APPLY = '--apply' in sys.argv

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if APPLY:
        c.execute('create table if not exists _q3small_bak as select * from questions where 0')
        for qid in PATCH:
            c.execute('insert into _q3small_bak select * from questions '
                      'where id=? and id not in (select id from _q3small_bak)', (qid,))
        c.commit()
        n = c.execute('select count(*) from _q3small_bak').fetchone()[0]
        print('备份 _q3small_bak 行数 =', n)

    for qid, fields in PATCH.items():
        row = c.execute('select id,resource_id,seq,qtype from questions where id=?', (qid,)).fetchone()
        print('=' * 80)
        print('#' + str(qid), 'rid', row[1], 'seq', row[2], row[3])
        for k, v in fields.items():
            print('  %-9s len=%d' % (k, len(v)))
        if APPLY:
            sets = ', '.join('%s=?' % k for k in fields.keys())
            c.execute('update questions set %s where id=?' % sets, list(fields.values()) + [qid])
    if APPLY:
        c.commit()
        print('\n已提交', len(PATCH), '题')
    else:
        print('\n(dry run，未写库；加 --apply 执行)')
