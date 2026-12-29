#!/usr/bin/env python3
"""D666：按源卷 PDF 第22-24页重建 #1268671 题干与解析。
原解析公式大量抽空（y＝ / ∴ ＝ ）、点评错置并重复、混入跃哥数学水印插图和二维码。
默认 dry-run，--apply 落盘；整行备份并写 q_review_log。
"""
import argparse
import datetime
import json
import os
import sqlite3
import sys

sys.path.insert(0, 'E:/jin/netclass')
import config

QID = 1268671
RID = 18350
CODE = 'D666-ANA'

STEM = (
    '如图，l₁，l₂ 分别是反比例函数 y＝(k)/(x)（k＞2）和 y＝(2)/(x) 在第一象限内的图象，'
    '点 A 在 l₁ 上，线段 OA 交 l₂ 于点 B，作 AC⊥x 轴于点 C，交 l₂ 于点 D，延长 OD 交 l₁ 于点 E，'
    '作 EF⊥x 轴于点 F，下列结论：\n'
    '①S△AOD＝S四边形CDEF；\n'
    '②BD∥AE；\n'
    '③(BD)/(AE)＝(2)/(k)；\n'
    '④EF²＝AC•CD．\n'
    '其中正确的是 ______（填序号）\n'
    '【IMG:p18350_p22_1.png】'
)

ANALYSIS = (
    '【分析】由反比例函数的性质可得 S△AOC＝(k)/(2)＝S△OEF，可得 S△AOD＝S四边形CDEF；故①正确；'
    '通过证明 △OBH∽△OAC，可得 OB/OA＝√((2)/(k))，可证 △BOD∽△AOE，可得 ∠OBD＝∠OAE，'
    '(BD)/(AE)＝OB/OA＝√((2)/(k))，可证 BD∥AE，故②正确；故③错误；'
    '设点 A（a，(k)/(a)），则点 D（a，(2)/(a)），点 C（a，0），可求 AC•CD 的值，'
    '由相似三角形的性质可求 EF 的长，即可判断④正确，即可求解．\n'
    '【解答】解：∵点 A，点 E 在反比例函数 y＝(k)/(x) 的图象上，\n'
    '∴S△AOC＝(k)/(2)＝S△OEF，\n'
    '∴S△AOD＝S四边形CDEF；故①正确；\n'
    '如图，过点 B 作 BH⊥OC 于 H，\n'
    '【IMG:p18350_p23_6.png】\n'
    '∴BH∥AC，\n'
    '∴△OBH∽△OAC，\n'
    '∴(S△OBH)/(S△OAC)＝(OB²)/(OA²)，\n'
    '∴(OB²)/(OA²)＝(2)/(k)，\n'
    '∴OB/OA＝√((2)/(k))，\n'
    '同理可证：OD/OE＝√((2)/(k))，\n'
    '∴(OD)/(OE)＝(OB)/(OA)，\n'
    '又∵∠BOD＝∠AOE，\n'
    '∴△BOD∽△AOE，\n'
    '∴∠OBD＝∠OAE，(BD)/(AE)＝OB/OA＝√((2)/(k))，故③错误，\n'
    '∴BD∥AE，故②正确；\n'
    '设点 A（a，(k)/(a)），则点 D（a，(2)/(a)），点 C（a，0），\n'
    '∴AC＝(k)/(a)，CD＝(2)/(a)，\n'
    '∴AC•CD＝(2k)/(a²)，\n'
    '∵CD∥EF，\n'
    '∴△ODC∽△OEF，\n'
    '∴(CD)/(EF)＝(OD)/(OE)＝√((2)/(k))，\n'
    '∴EF＝(CD)/(√((2)/(k)))＝(√(2k))/(a)，\n'
    '∴EF²＝(2k)/(a²)＝AC•CD，故④正确；\n'
    '故答案为：①②④．\n'
    '【点评】本题是反比例函数综合题，考查了反比例函数的性质，相似三角形的判定和性质，'
    '利用参数表示线段的长是解题的关键．'
)

IMAGES = json.dumps(['p18350_p22_1.png', 'p18350_p23_6.png'], ensure_ascii=False)
DETAIL = '按源卷 p22-24 重建题干与解析全部公式（线性分式/根号）；去错位点评与重复残段；剔除跃哥数学水印/二维码图引用'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    c = sqlite3.connect(config.DB_PATH, timeout=180)
    c.execute('PRAGMA busy_timeout=180000')
    c.row_factory = sqlite3.Row
    old = dict(c.execute('SELECT * FROM questions WHERE id=?', (QID,)).fetchone())
    print('old stem len=%d analysis len=%d images=%s' % (len(old['stem']), len(old['analysis']), old['images']))
    print('new stem len=%d analysis len=%d images=%s' % (len(STEM), len(ANALYSIS), IMAGES))
    assert old['answer'].strip().startswith('①②④')
    if not args.apply:
        print('[dry-run] 未落盘。加 --apply 执行。')
        return
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bak = os.path.join('E:/jin/netclass/data/backup', 'd666_1268671_%s.json' % ts)
    with open(bak, 'w', encoding='utf-8') as f:
        json.dump(old, f, ensure_ascii=False)
    print('备份:', bak)
    c.execute('UPDATE questions SET stem=?,analysis=?,images=? WHERE id=?', (STEM, ANALYSIS, IMAGES, QID))
    c.execute('INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)',
              (QID, RID, CODE, 'fix', DETAIL, 0, datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    c.commit()
    row = c.execute('SELECT answer,options FROM questions WHERE id=?', (QID,)).fetchone()
    assert row['answer'] == old['answer'] and row['options'] == old['options']
    print('落盘完成，答案/选项未动')


if __name__ == '__main__':
    main()
