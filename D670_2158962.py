#!/usr/bin/env python3
"""D670：按源卷（rid 16775 第 9 页第 14 题）重建 #2158962 题干、答案与解析。

原记录把 PDF 公式对象抽成散行：题干 `1/m+1/n` 塌成 `m1+1n` 且答案分子 2022
掉到题干末尾，answer 只剩 2023；解析里 (m+n)/(mn)、2022/2023、b/a、c/a
全被拍平成上下多行（D667 巡检 R18 formula_blank 命中）。

分式统一写成 mathfmt 可渲染的 (A)/(B)；答案写 2022/2023 线性式，
保证 grader.judge_fill 的 norm 比对能认学生输入的分数。
默认 dry-run，--apply 落盘；整行备份并写 q_review_log，顺带清掉已修的巡检 flag。
"""
import argparse
import datetime
import json
import os
import sqlite3
import sys

sys.path.insert(0, 'E:/jin/netclass')
import config
import qa

QID = 2158962
RID = 16775
CODE = 'D670-ANA'

STEM = '若m，n是一元二次方程x²+2022x-2023=0的两个实数根，则(1)/(m)+(1)/(n)=___________．'

ANSWER = '2022/2023'

ANALYSIS = (
    '【分析】根据一元二次方程根与系数的关系可得：m+n=-2022，mn=-2023，进而即可求解．\n'
    '【详解】解：∵m，n是一元二次方程x²+2022x-2023=0的两个实数根，\n'
    '∴m+n=-2022，mn=-2023，\n'
    '∴(1)/(m)+(1)/(n)=(m+n)/(mn)=(2022)/(2023)，\n'
    '故答案为：(2022)/(2023)．\n'
    '【点评】本题主要考查一元二次方程根与系数的关系，'
    '掌握两根之和=-(b)/(a)，两根之积=(c)/(a)是解题的关键．'
)

DETAIL = ('按源卷 p9 第14题重建题干 1/m+1/n、答案 2022/2023 与整段解析'
          '（(m+n)/(mn)、2022/2023、-b/a、c/a 线性分式），恢复【分析】【详解】【点评】结构')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    c = sqlite3.connect(config.DB_PATH, timeout=180)
    c.execute('PRAGMA busy_timeout=180000')
    c.row_factory = sqlite3.Row
    old = dict(c.execute('SELECT * FROM questions WHERE id=?', (QID,)).fetchone())
    assert old['resource_id'] == RID and old['qtype'] == 'fill'
    assert old['stem'].endswith('\n2022') and old['answer'].strip() == '2023'
    assert 'm n mm' in old['analysis']
    print('old stem=%r answer=%r analysis len=%d' %
          (old['stem'], old['answer'], len(old['analysis'])))
    print('new stem=%r answer=%r analysis len=%d' % (STEM, ANSWER, len(ANALYSIS)))

    # 用新文本预跑一遍判据，确认没有新 flag（除已存在的巡检 formula_blank）
    probe = dict(old)
    probe.update({'stem': STEM, 'answer': ANSWER, 'analysis': ANALYSIS})
    hits = qa.check_q(probe)
    print('qa.check_q on new text:', hits)
    assert not hits, '新文本仍命中判据，先别落盘'

    if not args.apply:
        print('[dry-run] 未落盘。加 --apply 执行。')
        return

    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bak = os.path.join('E:/jin/netclass/data/backup', 'd670_2158962_%s.json' % ts)
    with open(bak, 'w', encoding='utf-8') as f:
        json.dump(old, f, ensure_ascii=False)
    print('整行备份:', bak)

    c.execute('UPDATE questions SET stem=?,answer=?,analysis=? WHERE id=?',
              (STEM, ANSWER, ANALYSIS, QID))
    nflag = c.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='formula_blank' AND active=1",
                      (QID,)).rowcount
    c.execute('INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)',
              (QID, RID, CODE, 'fix', DETAIL + ('；清巡检 flag %d 条' % nflag), 0,
               datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    c.commit()

    row = dict(c.execute('SELECT * FROM questions WHERE id=?', (QID,)).fetchone())
    for k in old:
        if k not in ('stem', 'answer', 'analysis'):
            assert row[k] == old[k], '字段 %s 被意外改动' % k
    print('落盘完成；清巡检 flag %d 条；其余字段（options/images/points/score/pickable 等）未动' % nflag)


if __name__ == '__main__':
    main()
