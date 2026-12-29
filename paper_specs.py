# -*- coding: utf-8 -*-
"""试卷结构模板：智能组卷按真考卷的题型数量和分值出题。

数据来源（2025 年深圳中考真题卷面，2026-12 逐卷核对）：
  · 深圳市教育局《关于做好2025年高中阶段学校考试招生工作的通知》
    语文120 / 数学100 / 英语100（听说25）/ 物理与化学合卷120（物理70 含实验7、化学50 含实验5）
    历史70 / 道法50 / 体育50，总分610
  · 2025 年深圳中考真题卷面：
    数学 20 题 100 分（选 8×3、填 5×3、解答 7 题 6/7/8/8/9/10/13＝61），90 分钟
    化学 14 题 45 分（选 10×1.5、非选择 4 题 30 分），40 分钟；实验操作 5 分另考，不计入卷面
    物理 16 题 63 分（选 6×2、填空 3 题 2/3/3、非选择 7 题 4/6/5/7/7/6/8），60 分钟；实验操作 7 分另考

只收录已对着真题卷面核过「题型数量 + 每题分值」的科目；没核实的科目退回「自由配题」，
避免出一张结构不对的卷子。物理的作图/实验/综合题在题库里都归在解答题（solve），
按位置给分值，题型标签可能不完全对应。
"""

# sections: kind 对应题库题型（choice/fill/calc/solve），scores 是逐题分值；给 per 表示每题同分
SPECS = {
    '数学': {
        'name': '深圳中考·数学',
        'stage': '初中',
        'total': 100,
        'minutes': 90,
        'note': '2025 真题：单选 8×3＝24，填空 5×3＝15，解答 7 题 6/7/8/8/9/10/13＝61，满分 100、20 题。',
        'sections': [
            {'kind': 'choice', 'per': 3, 'n': 8},
            {'kind': 'fill', 'per': 3, 'n': 5},
            {'kind': 'solve', 'scores': [6, 7, 8, 8, 9, 10, 13]},
        ],
    },
    '化学': {
        'name': '深圳中考·化学',
        'stage': '初中',
        'total': 45,
        'minutes': 40,
        'note': '2025 真题（文化课卷面 45 分，实验操作 5 分另考）：单选 10×1.5＝15，'
                '非选择 4 题：科普阅读 6、实验探究 8、工艺流程 8、综合计算 8，共 14 题。',
        'sections': [
            {'kind': 'choice', 'per': 1.5, 'n': 10},
            {'kind': 'solve', 'sub': '科普阅读', 'scores': [6]},
            {'kind': 'solve', 'sub': '实验探究', 'scores': [8]},
            {'kind': 'solve', 'sub': '工艺流程', 'scores': [8]},
            {'kind': 'solve', 'sub': '综合计算', 'scores': [8]},
        ],
    },
    '物理': {
        'name': '深圳中考·物理',
        'stage': '初中',
        'total': 63,
        'minutes': 60,
        'note': '2025 真题（文化课卷面 63 分，实验操作 7 分另考）：单选 6×2＝12，填空 3 题 2/3/3＝8，'
                '作图 1 题 4 分，实验 2 题 6/5 分，计算 2 题 7/7 分，综合与科普阅读 2 题 6/8 分，共 16 题。',
        'sections': [
            {'kind': 'choice', 'per': 2, 'n': 6},
            {'kind': 'fill', 'scores': [2, 3, 3]},
            {'kind': 'solve', 'sub': '作图', 'scores': [4]},
            {'kind': 'solve', 'sub': '实验', 'scores': [6, 5]},
            {'kind': 'solve', 'sub': '计算', 'scores': [7, 7]},
            {'kind': 'solve', 'sub': '科普', 'scores': [6, 8]},
        ],
    },
}


def for_paper(grade, subject):
    """取某个年级科目的卷型模板；年级不是初中或该科未核对过，返回 None（走自由配题）"""
    spec = SPECS.get((subject or '').strip())
    if not spec:
        return None
    g = (grade or '').strip()
    # 组卷页的年级下拉给的是「九年级 / 八年级 / 初中（全学段）」，都算初中段
    if not (g.startswith('初中') or g in ('七年级', '八年级', '九年级')):
        return None
    sections = []
    for s in spec['sections']:
        scores = s.get('scores')
        if not scores:
            scores = [s.get('per') or 0] * int(s.get('n') or 0)
        scores = [float(x) for x in scores]
        if not scores:
            continue
        sections.append({'kind': s['kind'], 'sub': s.get('sub') or '', 'scores': scores, 'n': len(scores),
                         'sum': round(sum(scores), 1)})
    if not sections:
        return None
    # 同一题型可能有几段（物理解答题拆成作图/实验/计算/科普），数量与分值要累加，不能互相覆盖
    quota, scores_by_kind = {}, {}
    for s in sections:
        quota[s['kind']] = quota.get(s['kind'], 0) + s['n']
        scores_by_kind.setdefault(s['kind'], []).extend(s['scores'])
    return {
        'name': spec['name'],
        'note': spec['note'],
        'total': round(sum(s['sum'] for s in sections), 1),
        'minutes': spec.get('minutes'),
        'sections': sections,
        'n': sum(s['n'] for s in sections),
        'quota': quota,
        'scores_by_kind': scores_by_kind,
    }
