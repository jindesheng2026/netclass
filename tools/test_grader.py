# -*- coding: utf-8 -*-
"""判分器矩阵测试：选择 / 判断 / 填空 / 解答 的边界情况

用法：python tools/test_grader.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import grader

ok = fail = 0
bad = []


def chk(name, got, want):
    global ok, fail
    if got == want:
        ok += 1
    else:
        fail += 1
        bad.append('%s 得到 %r 期望 %r' % (name, got, want))
        print('  [!!] %s 得到 %r 期望 %r' % (name, got, want))


def q(qtype, answer, stem='', score=3.0, analysis=''):
    return {'qtype': qtype, 'answer': answer, 'stem': stem, 'score': score, 'analysis': analysis}


def verdict(qq, ua):
    return grader.grade_question(qq, ua)[0]


def score(qq, ua):
    return grader.grade_question(qq, ua)[1]


print('1) 选择题')
chk('A 答 A', verdict(q('choice', 'A'), 'A'), 'right')
chk('A 答 a', verdict(q('choice', 'A'), 'a'), 'right')
chk('A 答 B', verdict(q('choice', 'A'), 'B'), 'wrong')
chk('A 答 AB', verdict(q('choice', 'A'), 'AB'), 'wrong')
chk('AB 答 BA', verdict(q('choice', 'AB'), 'BA'), 'right')
chk('AB 答 A', verdict(q('choice', 'AB'), 'A'), 'wrong')
chk('空答', verdict(q('choice', 'A'), ''), 'blank')
chk('答对得满分', score(q('choice', 'A', score=3), 'A'), 3.0)
chk('答错得 0', score(q('choice', 'A', score=3), 'B'), 0.0)

print('2) 判断题')
# 答案标「错误」：学生答这些应为对
for txt in ('错', '×', 'x', '错误', '否', 'F', 'false', '0'):
    chk('答案"错误"，学生答"%s"' % txt, verdict(q('judge', '错误'), txt), 'right')
# 答案标「错误」：学生答这些应为错
for txt in ('对', '√', '正确', '是', 'T', 'true', '1'):
    chk('答案"错误"，学生答"%s"应判错' % txt, verdict(q('judge', '错误'), txt), 'wrong')
# 答案标「正确」：学生答这些应为对
for txt in ('对', '√', '正确', '是', 'T', 'yes', '1'):
    chk('答案"正确"，学生答"%s"' % txt, verdict(q('judge', '正确'), txt), 'right')
# 答案标「正确」：学生答这些应为错（含否定式）
for txt in ('错', '×', '错误', '否', 'F', '不对', '不正确', '错的'):
    chk('答案"正确"，学生答"%s"应判错' % txt, verdict(q('judge', '正确'), txt), 'wrong')

print('3) 填空题')
chk('数值相同', verdict(q('fill', '5', 'x=__'), '5'), 'right')
chk('数值带单位', verdict(q('fill', '5', 'x=__'), '5厘米'), 'right')
chk('数值不同', verdict(q('fill', '5', 'x=__'), '6'), 'wrong')
chk('分数等值', verdict(q('fill', '1/2', 'x=__'), '0.5'), 'right')
chk('多空全对', verdict(q('fill', '2；3', 'a=__，b=__'), '2,3'), 'right')
chk('多空对一个', verdict(q('fill', '2；3', 'a=__，b=__'), '2,5'), 'partial')
chk('多空对一个得分一半', score(q('fill', '2；3', 'a=__，b=__', score=3), '2,5'), 1.5)
chk('空答', verdict(q('fill', '5', 'x=__'), ''), 'blank')

print('4) 解答题')
sq = q('solve', '解：设x=3，代入得 y=7，所以面积为 21 平方厘米。', '求面积', score=7,
       analysis='先求x，再求y，最后算面积')
chk('空答 blank', verdict(sq, ''), 'blank')
chk('完全不会', verdict(sq, '不会'), 'pending')
s1 = score(sq, 'x=3')
s2 = score(sq, 'x=3 y=7 面积21平方厘米')
chk('写得越多分越高', s2 > s1, True)
chk('满分不超过满分', s2 <= 7.0, True)

print('\n结果：通过 %d，问题 %d' % (ok, fail))
for b in bad:
    print('  ·', b)
sys.exit(0 if fail == 0 else 1)
