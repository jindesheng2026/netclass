# -*- coding: utf-8 -*-
"""学情分析：知识点掌握度、漏洞清单、复习资源推荐"""
import json
import db
from knowledge import clean_unit

LEVELS = [('薄弱', 0.6), ('需巩固', 0.85), ('已掌握', 1.01)]


def level_of(rate):
    for name, threshold in LEVELS:
        if rate < threshold:
            return name
    return '已掌握'


def _tags(q):
    try:
        pts = q.get('_points') if isinstance(q, dict) else None
        if pts:
            return pts
        raw = q.get('points') or '[]'
        return json.loads(raw) if isinstance(raw, str) else list(raw)
    except Exception:
        return []


def tag_report(pairs):
    """pairs: [(question, verdict, score)] -> 按知识点汇总"""
    stats = {}
    for q, verdict, score in pairs:
        tags = q.get('tag_list') or _tags(q)
        if not tags:
            tags = ['未标注知识点']
        for t in tags:
            t = clean_unit(t) or t
            s = stats.setdefault(t, {'tag': t, 'n': 0, 'right': 0, 'score': 0.0, 'full': 0.0,
                                     'wrong_list': []})
            s['n'] += 1
            s['full'] += float(q['score'])
            s['score'] += float(score or 0)
            if verdict == 'right':
                s['right'] += 1
            if verdict in ('wrong', 'partial', 'blank'):
                s['wrong_list'].append(q.get('seq'))
    out = []
    for t, s in stats.items():
        rate = s['score'] / s['full'] if s['full'] else 0
        out.append({
            'tag': t, 'n': s['n'], 'right': s['right'],
            'rate': round(rate, 3),
            'level': level_of(rate),
            'seqs': s['wrong_list'][:8],
        })
    out.sort(key=lambda x: (x['rate'], -x['n']))
    return out


def suggest_resources(tags, subject, grade, limit_each=3):
    rows = []
    for t in tags[:5]:
        kw = clean_unit(t)
        if not kw or len(kw) < 2:
            continue
        sql = ('SELECT id, name, category, grade, stage FROM resources '
               'WHERE subject=? AND (grade=? OR grade="" OR grade="通用") '
               'AND dup_of IS NULL AND name LIKE ? '
               'AND category IN ("讲义","专项突破","同步练","教辅整书","专题训练") '
               'ORDER BY (name LIKE ?) DESC, length(name) ASC LIMIT ?')
        got = db.qall(sql, (subject, grade, '%' + kw + '%', '%' + kw + '%', limit_each))
        for g in got:
            g['tag'] = kw
            rows.append(g)
    return rows


def advice(tag_stats, score_rate):
    weak = [t for t in tag_stats if t['level'] == '薄弱'][:4]
    mid = [t for t in tag_stats if t['level'] == '需巩固'][:4]
    lines = []
    if score_rate >= 0.85:
        lines.append('整体掌握较好，本次正确率 %.0f%%，可以进入下一单元的拔高训练。' % (score_rate * 100))
    elif score_rate >= 0.6:
        lines.append('基础题基本能做，但在综合应用上还不稳（得分率 %.0f%%）。' % (score_rate * 100))
    else:
        lines.append('本次得分率 %.0f%%，说明相关概念和基本方法还没过关，建议先回到课本与讲义补概念。' % (score_rate * 100))
    if weak:
        lines.append('最需要补的是：' + '、'.join(t['tag'] for t in weak) + '，这几块错误最集中。')
    if mid:
        lines.append('其次是：' + '、'.join(t['tag'] for t in mid) + '，属于“会一点但不熟”，需要限时专项练。')
    if not weak and not mid:
        lines.append('没有明显漏洞，建议保持每周一次限时训练，防止遗忘。')
    plan = []
    step = 1
    for t in (weak + mid)[:3]:
        plan.append('%d. %s：先看讲义/例题，再做 10 题同类专项，错题当天重做一遍。' % (step, t['tag']))
        step += 1
    return lines, plan
