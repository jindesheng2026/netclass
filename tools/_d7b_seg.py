# -*- coding: utf-8 -*-
"""七下标准套卷：检测「原卷+答案解析段」合体，验证整段剥离规则"""
import os, sys, re, statistics
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P
P.MEDIA_DIR = r'E:\jin\netclass\data\export\_d7b_media'
from difflib import SequenceMatcher

ROOT = r'D:\资料库\04 待归类\新增初中数学试卷\七下数学'


def han(s):
    return re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]', '', s or '')


def seg_of(qs):
    """返回 (i0, tail, head, med, matched_ratio, ans_ratio)"""
    first = {}
    for i, q in enumerate(qs):
        n = q.get('_num')
        if n and n not in first:
            first[n] = i
    i0 = None
    for i, q in enumerate(qs):
        n = q.get('_num')
        if n and n in first and first[n] < i:
            i0 = i
            break
    if i0 is None:
        return None, [], qs, 0, 0, 0
    tail, head = qs[i0:], qs[:i0]
    hmap = {}
    for q in head:
        n = q.get('_num')
        if n and n not in hmap:
            hmap[n] = q
    rs, matched, ansn = [], 0, 0
    for q in tail:
        if (q.get('answer') or '').strip():
            ansn += 1
        h = hmap.get(q.get('_num'))
        if not h:
            rs.append(0.0)
            continue
        a, b = han(h.get('stem'))[:60], han(q.get('stem'))[:60]
        r = SequenceMatcher(None, a, b).ratio() if len(a) > 6 and len(b) > 6 else 0.0
        rs.append(r)
        if r >= 0.45:
            matched += 1
    med = statistics.median(rs) if rs else 0
    return i0, tail, head, med, matched / len(tail), ansn / len(tail)


def strip_seg(qs):
    i0, tail, head, med, mr, ar = seg_of(qs)
    if i0 is None or len(tail) < 5 or med < 0.55 or mr < 0.6:
        return qs, 0, (med, mr, ar)          # 不像答案段（含真多套卷），原样返回
    hmap = {}
    for q in head:
        n = q.get('_num')
        if n and n not in hmap:
            hmap[n] = q
    out = list(head)
    for t in tail:
        n = t.get('_num')
        h = hmap.get(n)
        at = (t.get('answer') or '').strip()
        if h is not None:
            a, b = han(h.get('stem'))[:60], han(t.get('stem'))[:60]
            r = SequenceMatcher(None, a, b).ratio() if len(a) > 6 and len(b) > 6 else 0.0
            ah = (h.get('answer') or '').strip()
            if r >= 0.45 or (not ah and at):
                if not ah and at:
                    h['answer'] = t['answer']
                if not (h.get('analysis') or '').strip() and t.get('analysis'):
                    h['analysis'] = t['analysis']
            continue                          # 题号已在原卷：只吸答案，绝不新增同号题
        if n:                                 # 原卷漏了该题号 → 由答案段补入
            hmap[n] = t
            out.append(t)
    try:
        out.sort(key=lambda q: float(q.get('_num')))
    except Exception:
        pass
    for i, q in enumerate(out, 1):
        q['seq'] = i
    return out, len(qs) - len(out), (med, mr, ar)


def strict_of(qs):
    nums = [q.get('_num') for q in qs]
    if not nums:
        return 'nq=0'
    if any(not n for n in nums):
        return '缺号%d' % sum(1 for n in nums if not n)
    dup = {n for n in nums if nums.count(n) > 1}
    if dup:
        return '重复%s' % sorted(dup, key=lambda x: (len(str(x)), str(x)))[:6]
    offs = [int(n) - int(q['seq']) for n, q in zip(nums, qs)]
    if len(set(offs)) > 1:
        return '偏移%s' % sorted(set(offs))[:5]
    return 'ok'


def merge_dup_by_num(qs):
    groups = {}
    for q in qs:
        n = q.get('_num')
        if n:
            groups.setdefault(n, []).append(q)
    drop = set()
    for g in groups.values():
        if len(g) < 2:
            continue
        base = max(g, key=lambda q: len(han(q.get('stem'))))
        ba = han(base.get('stem'))[:60]
        for q in g:
            if q is base:
                continue
            b = han(q.get('stem'))[:60]
            if len(ba) < 3 or len(b) < 3:
                # 极短题干（如「81的平方根是」）：只在完全相同、且不同时带答案时合并
                same = bool(ba) and ba == b and not (
                    (base.get('answer') or '').strip() and (q.get('answer') or '').strip())
            else:
                same = SequenceMatcher(None, ba, b).ratio() >= 0.45
            if same:
                if not (base.get('answer') or '').strip() and (q.get('answer') or '').strip():
                    base['answer'] = q['answer']
                if not (base.get('analysis') or '').strip() and q.get('analysis'):
                    base['analysis'] = q['analysis']
                drop.add(id(q))
    out = [q for q in qs if id(q) not in drop]
    for i, q in enumerate(out, 1):
        q['seq'] = i
    return out


files = []
for r, _d, fs in os.walk(ROOT):
    for f in fs:
        if ('期中' in f or '月考' in f) and f.lower().endswith('.pdf'):
            files.append(os.path.join(r, f))
files.sort()
for i, p in enumerate(files, 1):
    nm = os.path.splitext(os.path.basename(p))[0]
    r = {'id': -800 - i, 'path': p, 'name': os.path.basename(p),
         'ext': os.path.splitext(p)[1].lower(), 'subject': '数学', 'unit': ''}
    st, qs, msg, _q = P.parse_resource(r)[:4]
    n0 = len(qs)
    s0 = strict_of(qs)
    a0 = sum(1 for q in qs if (q.get('answer') or '').strip())
    qs3, ndrop, (med, mr, ar) = strip_seg(qs)      # ① 先剥答案段（按题号对齐）
    qs2 = merge_dup_by_num(qs3)                     # ② 再合并残余重复
    try:
        qs2.sort(key=lambda q: float(q.get('_num')))    # ③ 按题号归位
        for i, q in enumerate(qs2, 1):
            q['seq'] = i
    except Exception:
        pass
    s2 = strict_of(qs2)
    a2 = sum(1 for q in qs2 if (q.get('answer') or '').strip())
    print('%-30s nq%-3d→剥%-3d→%-3d 答%-3d→%-3d  段:med%.2f mr%.2f ar%.2f 剥%-3d | %-12s→%s'
          % (nm[:28], n0, len(qs3), len(qs2), a0, a2, med, mr, ar, ndrop, s0[:12], s2[:16]))
    print('      nums=%s' % [q.get('_num') for q in qs2][:40])
