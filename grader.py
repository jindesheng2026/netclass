# -*- coding: utf-8 -*-
"""自动批改：客观题精确判分，主观题按参考要点覆盖度初评"""
import re
import json
import unicodedata
from normalize import answer_text as norm

TRUE_SET = {'t', 'true', '对', '正确', '是', '√', 'v', 'yes', 'y', '1'}
FALSE_SET = {'f', 'false', '错', '错误', '否', '×', 'x', 'no', 'n', '0'}


def _num(s):
    s = norm(s)
    s = s.strip('.,;')
    m = re.fullmatch(r'-?\d+(?:\.\d+)?', s)
    if m:
        return float(s)
    m = re.fullmatch(r'\(?(-?\d+(?:\.\d+)?)\)?/\(?(-?\d+(?:\.\d+)?)\)?', s)
    if m:
        try:
            return float(m.group(1)) / float(m.group(2))
        except ZeroDivisionError:
            return None
    m = re.fullmatch(r'(-?\d+(?:\.\d+)?)%', s)
    if m:
        return float(m.group(1)) / 100
    return None


def answer_variants(answer):
    """参考答案按 ；/或/、 拆成多个可接受形式"""
    a = re.sub(r'【IMG:[^】]+】', ' ', answer or '')
    a = a.replace('答：', '').replace('答案：', '')
    parts = re.split(r'[；;]|或者|或', a)
    out = []
    for p in parts:
        p = p.strip().strip('。.')
        if p:
            out.append(p)
    return out or [a]


def judge_choice(q, user):
    right = set(c for c in re.findall(r'[A-Ea-e]', q['answer'] or '') if True)
    got = set(c.upper() for c in re.findall(r'[A-Ea-e]', user or ''))
    if not got:
        return False, 0.0
    return (got == right and bool(right)), 0.0


def judge_judge(q, user):
    u = norm(user)
    a = norm(q['answer'])
    def val(x):
        if not x:
            return None
        # 先认否定，否则「不对」「不正确」会因为有「对」「正确」被当成答对
        if x in FALSE_SET or '错' in x or '否' in x or x.startswith('不') or x.startswith('没'):
            return False
        if x in TRUE_SET or '正确' in x or '对' in x:
            return True
        return None
    uv, av = val(u), val(a)
    if av is None:
        return False, 0.0
    return (uv == av and uv is not None), 0.0


def judge_fill(q, user):
    """填空：按空逐一比对，支持多答案/数值容差"""
    blanks = max(1, len(re.findall(r'_{2,}|＿{2,}|（\s*）|\(\s*\)', q['stem'])) or 1)
    variants = answer_variants(q['answer'])
    u = norm(user)
    if not u:
        return False, 0.0
    # 拆分学生答案
    user_parts = [p for p in re.split(r'[;；,，、]|\s+', user) if p.strip()]
    ans_parts = []
    for v in variants:
        ans_parts.extend([p for p in re.split(r'[;；,，、]|\s+', v) if p.strip()])
    if blanks > 1 and len(ans_parts) >= 2 and len(user_parts) >= 1:
        n = min(blanks, len(ans_parts))
        hit = 0
        for i, ap in enumerate(ans_parts[:n]):
            up = user_parts[i] if i < len(user_parts) else ''
            if _match_one(ap, up):
                hit += 1
        ratio = hit / float(n)
        return ratio >= 0.999, round(ratio, 2)
    # 整体比对
    for ap in ans_parts or variants:
        if _match_one(ap, user):
            return True, 0.0
    return False, 0.0


def _match_one(ans, user):
    a, u = norm(ans), norm(user)
    if not a or not u:
        return False
    if a == u:
        return True
    na, nu = _num(a), _num(u)
    if na is not None and nu is not None:
        return abs(na - nu) < 1e-6
    # 含单位的数值比较
    ma = re.match(r'^(-?\d+(?:\.\d+)?)\s*([^\d]*)', a)
    mu = re.match(r'^(-?\d+(?:\.\d+)?)\s*([^\d]*)', u)
    if ma and mu and ma.group(1) == mu.group(1):
        return True
    if a in u or u in a:
        return len(a) >= 2
    return False


STOP = set('的了是在和有就都而及与及其这那为以对从到把被让使可很更也还你我他她它个之其中如下')


def judge_solve(q, user):
    """主观题：按参考答案要素覆盖度给初评分（需老师复核）"""
    full = float(q['score'])
    u = norm(user)
    if not u or len(u) < 2:
        return 'blank', 0.0, {}
    ref = (q['answer'] or '') + ' ' + (q.get('analysis') or '')
    tokens = set()
    for m in re.finditer(r'\d+(?:\.\d+)?', ref):
        if len(m.group(0)) >= 2:
            tokens.add(m.group(0))
    for m in re.finditer(r'[\u4e00-\u9fa5]{2,6}', ref):
        w = m.group(0)
        if any(ch in STOP for ch in w) and len(w) <= 2:
            continue
        tokens.add(w)
    if not tokens:
        return 'pending', 0.0, {}
    # 只取最有区分度的要素（数字优先 + 较长的词）
    picks = sorted(tokens, key=lambda t: (not t[0].isdigit(), -len(t)))[:40]
    hit = [t for t in picks if norm(t) in u]
    ratio = len(hit) / float(min(len(picks), 25))
    ratio = min(ratio, 1.0)
    # 结果值命中：答案中的数值出现在学生答案里，加成
    final_hit = any(norm(t) in u for t in list(tokens)[:0])
    score = round(full * ratio, 1)
    return 'pending', score, {'hit': hit[:8], 'ratio': round(ratio, 2)}


def grade_question(q, user_answer):
    t = q['qtype']
    ua = (user_answer or '').strip()
    # 题库本身没有答案（答案、解析都空）：判 noanswer、不计分。
    # 只有「无答案题可进卷」闸门关掉时才会抽到这种题；不这么判会把学生答对的题判成错。
    try:
        ref = (q['answer'] or '') + (q['analysis'] or '')
    except (KeyError, IndexError):
        ref = ''
    if not ref.strip():
        return 'noanswer', 0.0
    if not ua:
        return 'blank', 0.0
    if t in ('choice', 'multi'):
        ok, _r = judge_choice(q, ua)
        return ('right' if ok else 'wrong'), (float(q['score']) if ok else 0.0)
    if t == 'judge':
        ok, _r = judge_judge(q, ua)
        return ('right' if ok else 'wrong'), (float(q['score']) if ok else 0.0)
    if t == 'fill':
        ok, ratio = judge_fill(q, ua)
        if ok:
            return 'right', float(q['score'])
        if ratio > 0:
            return 'partial', round(float(q['score']) * ratio, 1)
        return 'wrong', 0.0
    # 解答题
    verdict, score, meta = judge_solve(q, ua)
    return verdict, score


def summarize_answers(items):
    """items: [(question_dict, verdict, score)] -> 分数汇总
    题库缺答案（verdict='noanswer'）的题不计入满分与得分，避免拉低学生总分。"""
    scored = [(q, s) for q, v, s in items if v != 'noanswer']
    na = [q for q, v, _s in items if v == 'noanswer']
    total = sum(float(q['score']) for q, _ in scored)
    auto = sum(float(s) for _, s in scored)
    obj_total = sum(float(q['score']) for q, _ in scored if q['qtype'] in ('choice', 'multi', 'judge', 'fill'))
    obj_score = sum(float(s) for q, s in scored if q['qtype'] in ('choice', 'multi', 'judge', 'fill'))
    pending_q = [(q, s) for q, v, s in items if v == 'pending']
    return {
        'total': round(total, 1),
        'auto': round(auto, 1),
        'obj_total': round(obj_total, 1),
        'obj_score': round(obj_score, 1),
        'pending_count': len(pending_q),
        'pending_score': round(sum(float(s) for _, s in pending_q), 1),
        'pending_full': round(sum(float(q['score']) for q, _ in pending_q), 1),
        'noanswer_count': len(na),
        'noanswer_full': round(sum(float(q['score']) for q in na), 1),
    }
