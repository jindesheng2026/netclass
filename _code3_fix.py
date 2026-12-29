# -*- coding: utf-8 -*-
"""§157 图和文字不匹配 3 题
python _code3_fix.py / --apply
"""
import sys, json
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = '--apply' in sys.argv
BAK = '_qimg3_bak'

NEW = {}

# #1285118：行内图内容与文字是对上的（6cm / 16cm / B / A / A / B / 圆柱图），
# 真正坏的是 answer「## 厘米」——数字被抽成 ##。统一文本化，只留圆柱配图。
NEW[1285118] = {
 'stem': (u'如图，圆柱形容器高为 6cm，底面周长为 16cm，在杯内壁杯底的点 B 处有一滴蜂蜜，'
          u'此时一只蚂蚁正好在杯子的上沿，与蜂蜜相对的点 A 处，则蚂蚁从 A 处沿内壁到达 B 处的最短距离为 ________．'
          u'【IMG:p26863_039.png】'),
 'answer': u'10 厘米',
 'analysis': (u'将圆柱侧面展开，蚂蚁从 A 到 B 的路线为一条线段：\n'
              u'水平方向为底面周长的一半，即 16÷2＝8（cm），竖直方向为圆柱的高 6cm，\n'
              u'∴最短距离＝√(8²+6²)＝10（cm）．\n'
              u'故答案为：10 厘米．'),
 'images': json.dumps([u'p26863_039.png']),
}

# #1293412：第 060 张图内容是「AD」，但原题是「长方形 ABCD 中 CD 边上一点」（配图 070 中 E 确在 DC 上）
NEW[1293412] = {
 'stem': (u'如图，已知点 E 是长方形 ABCD 中 CD 边上一点，将四边形 BCDE 沿直线 BE 折叠，'
          u'折叠后点 C 的对应点为 C′，点 D 的对应点为 D′，若点 A 在 C′D′ 上，且 AB＝10，AE＝5，'
          u'则 ________．【IMG:p27696_070.png】'),
 'images': json.dumps([u'p27696_070.png']),
}

# #1271458：选项 A/C 是分数图（9/2、11/2），B/D 是文字（3、4），且 D 尾部粘了板块标题乱码
NEW[1271458] = {
 'options': json.dumps([u'9/2', u'3', u'11/2', u'4'], ensure_ascii=False),
 'images': json.dumps([u'p25005_293.png', u'p25005_294.png', u'p25005_295.png', u'p25005_296.png',
                       u'p25005_297.png', u'p25005_298.png', u'p25005_299.png', u'p25005_300.png']),
}

def main():
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        if APPLY:
            c.execute('create table if not exists %s as select * from questions where 0' % BAK)
        print('== 同卷 answer 风格抽样（26863）==')
        for r in c.execute("select id,seq,answer from questions where resource_id=26863 and has_answer=1 limit 8").fetchall():
            print('  #%d seq%s  %s' % (r[0], r[1], (r[2] or '')[:40].replace('\n', ' ')))
        for qid, fields in NEW.items():
            r = c.execute('select ' + ','.join(fields.keys()) + ' from questions where id=?', (qid,)).fetchone()
            print('\n#%d' % qid)
            for i, k in enumerate(fields.keys()):
                print('  %-8s %s len %d -> %d' % (k, 'SAME' if (r[i] or '') == fields[k] else 'DIFF',
                                                  len(r[i] or ''), len(fields[k]))
                      )
        if not APPLY:
            print('\n[dry] 未写库')
            return
        for qid in NEW:
            c.execute('insert into %s select * from questions where id=? and id not in (select id from %s)' % (BAK, BAK), (qid,))
        for qid, fields in NEW.items():
            for k, v in fields.items():
                c.execute('update questions set %s=? where id=?' % k, (v, qid))
        c.commit()
        print('\n[apply] 修 %d 题，备份 %s' % (len(NEW), BAK))

if __name__ == '__main__':
    main()
