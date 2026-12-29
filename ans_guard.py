# -*- coding: utf-8 -*-
"""答案错配守卫（D405）

问题：答案段按题号跨板块兜底，判断题那块的「1.× 2.√ 3.√ 4.√ 5.×」会被配到后面
画图题/应用题的第 1~5 题上。卷 43133 实测：8 分的画图题答案是 √（原卷根本没有这个答案）。

判据只认题面结构，不看板块是否解析出来（板块常解析不到）：
A 对错符号（√ × ✓ ✗ 对 错）挂在「作图/操作题」或「求解类题」上 → 必错
  例外：题型 judge、题干有判断填空位（含 ____）、题干出现「判断」→ 放行
B 3 个以上裸数字挂在带设问（多少/几…/求/怎样）的解答题上 → 错配
  例外：题干是「简便计算/直接写出/口算/列式」这类本来就以算式作答的题
C 多个「数 比较符 数」串（比一比填空题的答案）挂在解答题上 → 错配

命中即清空答案、has_answer=0、留痕「待补」，前台显示「待补答案」而不是错答案。
"""
import re

SYM = re.compile(r'^[√×✓✗对错]{1,3}$')
BARE = re.compile(r'^\d{1,4}(\s+\d{1,4}){2,}$')
# 「比一比」填空题的答案：55>48 18<21 62>54。先去掉空白，再要求每段都是 数 比较符 数。
CMP = re.compile(r'^\d+(?:\.\d+)?(?:(?:>|<|≥|≤|=|＞|＜|＝)\d+(?:\.\d+)?)+$')
OPS = re.compile(r'>|<|≥|≤|=|＞|＜|＝')
ASK = re.compile(r'(多少|几[个只人元米千克时天分秒倍]|求[^解]|怎样|如何)')
# 答案本来就是算式的题：简便计算、直接写得数、口算、列式、竖式
CALC = re.compile(r'(简便|直接写出|口算|计算下面|列式|竖式|脱式|递等)')
# 作图/操作题：这类题的答案绝不可能只有 √ ×
DRAW = re.compile(r'(画|作图|涂色|描|平移|旋转|方格|标出|圈出|连一连)')
# 求解类动作词
SOLVEW = re.compile(r'(求|计算|解方程|列式|证明|化简|解比例)')
# 判断填空位：（）、（____）、（　）都算
BLANK = re.compile(r'[（(][\s_＿…·\.、\u3000]*[）)]')
# 多小问综合题：（1）（2）（3）…这种题答案不可能只有一个符号
MULTI = re.compile(r'（\s*[1-9１-９]\s*）|\(\s*[1-9]\s*\)')
# 本来就是勾选/判断作答的题：□ 里打√、「谁说得对」这类
NOGUARD = re.compile(r'(□|画“√”|画"√"|打“√”|打√|√或×|判断)')
# 答案本来就是序列的题：按从小到大排列、排序
SEQ = re.compile(r'(从小到大|从大到小|排列|排序|按顺序)')
IMG = re.compile(r'【IMG:[^】]*】')


def _tail(stem):
    s = IMG.sub(' ', stem or '')
    s = re.sub(r'[\s　]+', '', s)
    return s[-8:]


def judge(q):
    """返回错配原因，None 表示不动"""
    a = str(q.get('answer') or '').strip()
    if not a:
        return None
    stem = str(q.get('stem') or '')
    plain = IMG.sub(' ', stem)
    if SYM.match(a):
        if (q.get('qtype') or '') == 'judge' or NOGUARD.search(stem):
            return None
        if len(MULTI.findall(plain)) >= 2:
            return '对错符号 %s，题干是多小问综合题' % a
        if BLANK.search(plain):
            return None
        if DRAW.search(stem):
            return '对错符号 %s，题干是作图/操作题' % a
        if (q.get('qtype') or '') == 'solve' and (len(plain) >= 70 or SOLVEW.search(stem)):
            return '对错符号 %s，题干是求解题' % a
        return None
    if BARE.match(a):
        if (q.get('qtype') or '') != 'solve':
            return None
        if not ASK.search(stem) or CALC.search(stem) or SEQ.search(stem):
            return None
        return '裸数串 %s，题干是设问解答题' % a[:20]
    if CMP.match(re.sub(r'[\s，,]+', '', a)):
        if (q.get('qtype') or '') != 'solve':
            return None
        if len(OPS.findall(a)) < 3:
            return None
        if re.search(r'[\u4e00-\u9fa5]{2,}', a):
            return None
        if CALC.search(stem) or SEQ.search(stem):
            return None
        return '比较串 %s，不是解答题答案' % a[:24]
    return None


def apply(qs):
    """就地清空错配答案，返回 (处置数, 明细)"""
    out = []
    for q in qs:
        why = judge(q)
        if not why:
            continue
        old = q.get('answer')
        q['answer'] = ''
        q['has_answer'] = 0
        q['_ans_guard'] = why
        out.append((q.get('_num') or q.get('seq'), old, why))
    return len(out), out
