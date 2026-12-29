# -*- coding: utf-8 -*-
"""草稿/试卷题号一致性工具（纯函数，便于单测）。

遇到的问题：
  · paper_drafts / exams 只存 question_ids JSON，题目被删除或 pickable 变 0 后
    预览/导出静默跳过或继续展示；
  · cfg['scores'] 按原题下标对齐，剔除题后如果不重建 scores，后续分值会错位。

这里统一做：
  · split_valid_ids：按当前闸门区分「缺失」与「不合格」，保留原题下标的对应关系；
  · build_draft_items：只保留有效题，重建连续题号，并按原下标取分值（sticky score）；
  · clean_scores：剔除题后同步压缩 scores 数组，供写回 paper_drafts.config。
"""


def split_valid_ids(ids, qmap, validator=None):
    """返回 (kept, dropped)。

    kept: [(orig_idx, qid), ...]（原下标从 0 开始）
    dropped: [{'index': orig_idx, 'qid': qid, 'reason': '缺失'|'...'}, ...]
    validator(q) 返回 bool、str/None 原因，或 (ok, reason)。
    """
    kept, dropped = [], []
    for idx, qid in enumerate(ids or []):
        q = qmap.get(qid)
        if q is None:
            dropped.append({'index': idx, 'qid': qid, 'reason': '题库中已不存在'})
            continue
        if validator is None:
            ok, reason = True, ''
        else:
            r = validator(q)
            if isinstance(r, tuple):
                ok, reason = bool(r[0]), (r[1] or '')
            elif isinstance(r, (list, set)):
                ok, reason = (not r), ('；'.join(str(x) for x in r) if r else '')
            elif isinstance(r, str):
                ok, reason = False, r
            else:
                ok, reason = bool(r), ''
        if ok:
            kept.append((idx, qid))
        else:
            dropped.append({'index': idx, 'qid': qid, 'reason': reason or '不符合当前组卷闸门'})
    return kept, dropped


def clean_scores(kept_idxs, scores):
    """按保留的原下标压缩 scores；scores 为空返回 None。"""
    if not scores:
        return None
    return [scores[i] if 0 <= i < len(scores) else None for i in kept_idxs]


def build_draft_items(ids, qmap, validator, scores=None, mode='paper',
                      kind_fn=None, kind_scores=None, default_score=5.0):
    """生成预览/确认/导出用的题项（带连续 seq 与 plan_score）。

    返回 (items, dropped)。items 中每题保留 `_orig_idx` 便于排查。
    """
    kept, dropped = split_valid_ids(ids, qmap, validator)
    items = []
    for seq, (orig_idx, qid) in enumerate(kept, 1):
        q = dict(qmap[qid])
        q['seq'] = seq
        q['_orig_idx'] = orig_idx
        if scores and orig_idx < len(scores) and scores[orig_idx]:
            q['plan_score'] = float(scores[orig_idx])
        elif mode == 'paper':
            kind = kind_fn(q) if kind_fn else (q.get('qtype') or '')
            q['plan_score'] = float((kind_scores or {}).get(kind, default_score))
        else:
            q['plan_score'] = float(q.get('score') or default_score)
        items.append(q)
    return items, dropped
