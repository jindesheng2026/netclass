# -*- coding: utf-8 -*-
"""重解析保护：不让手工补的答案在重跑时蒸发（D202）。

场景：学生版/原卷版本身没答案，答案是通过「从教师版搬运」「老师手工补录」写进
questions.answer 的；force 重解析会 DELETE 旧题再写新题，答案跟着题一起没了。
做法：写库前给旧答案拍快照，新题里题干一致却没答案的按原样回填。两级匹配：
  1) 归一化题干全文 md5 完全相同（最稳）；
  2) 全文没对上时，退到「题干前 60 字 + 长度差 ≤20 字」，且该前缀在旧卷里只对应
     唯一一个答案——宁可漏回填，不可错配答案。
"""
import hashlib

import dedupe

HEAD = 60


def key(stem):
    """题干指纹（只看文字，去图片标记与空白）。太短的不参与，避免把「计算：」这种串成一类。"""
    s = dedupe.norm(stem)
    if len(s) < 8:
        return None
    return hashlib.md5(s.encode('utf-8')).hexdigest()[:20]


def head_of(stem):
    """题干前缀键 + 原文长度，用于全文匹配失败时的兜底。"""
    s = dedupe.norm(stem)
    if len(s) < 40:
        return None, 0
    return s[:HEAD], len(s)


def snap(conn, rid):
    """当前库里这道卷「有答案」的题 -> (全文索引, 前缀索引)"""
    rows = conn.execute(
        "SELECT stem, answer, analysis FROM questions "
        "WHERE resource_id=? AND trim(coalesce(answer,''))<>''", (rid,)).fetchall()
    full, head = {}, {}
    for stem, ans, ana in rows:
        k = key(stem)
        if k and k not in full:
            full[k] = (ans or '', ana or '')
        h, ln = head_of(stem)
        if not h:
            continue
        val = (ans or '', ana or '', ln)
        if h in head and head[h] != val:
            head[h] = None          # 前缀对应多个不同答案：不猜
        elif h not in head:
            head[h] = val
    return (full, head)


def fill(qs, snapd):
    """把快照回填到本次解析出的题上，返回回填条数（只填空答案的题）"""
    full, head = snapd
    n = 0
    for q in qs:
        if (q.get('answer') or '').strip():
            continue
        hit = None
        k = key(q.get('stem'))
        if k:
            hit = full.get(k)
        if not hit:
            h, ln = head_of(q.get('stem'))
            cand = head.get(h) if h else None
            if cand and abs(cand[2] - ln) <= 20:
                hit = (cand[0], cand[1])
        if not hit:
            continue
        q['answer'] = hit[0]
        if hit[1] and not (q.get('analysis') or '').strip():
            q['analysis'] = hit[1]
        q['has_answer'] = 1
        n += 1
    return n


def index(qs):
    """把「这次解析出来的题」按题干建成索引，供回写到库内旧题用（D206）。
    只收有答案的题；同一指纹出现多个不同答案时不猜。"""
    full, head = {}, {}
    for q in qs:
        ans = (q.get('answer') or '').strip()
        if not ans:
            continue
        ana = q.get('analysis') or ''
        k = key(q.get('stem'))
        if k:
            if k not in full:
                full[k] = (ans, ana)
            elif full[k] is not None and full[k][0] != ans:
                full[k] = None
        h, ln = head_of(q.get('stem'))
        if not h:
            continue
        val = (ans, ana, ln)
        if h in head and head[h] and head[h][:2] != val[:2]:
            head[h] = None
        elif h not in head:
            head[h] = val
    return (full, head)


def backfill_conn(conn, rid, idx, dry=False):
    """把索引里的答案补到该卷库内「没有答案」的旧题上，题 id / 题号一律不动。
    返回 (补的题数, 明细[(qid, seq)])。干燥模式只统计不写。"""
    full, head = idx
    rows = conn.execute(
        "SELECT id, seq, stem FROM questions WHERE resource_id=? "
        "AND trim(coalesce(answer,''))=''", (rid,)).fetchall()
    hit = []
    for qid, seq, stem in rows:
        ans = ana = None
        k = key(stem)
        if k:
            v = full.get(k)
            if v:
                ans, ana = v
        if not ans:
            h, ln = head_of(stem)
            v = head.get(h) if h else None
            if v and abs(v[2] - ln) <= 20:
                ans, ana = v[0], v[1]
        if not ans:
            continue
        hit.append((qid, seq, ans, ana))
        if not dry:
            conn.execute("UPDATE questions SET answer=?, analysis=CASE WHEN trim(coalesce(analysis,''))='' "
                         "THEN ? ELSE analysis END, has_answer=1 WHERE id=?", (ans, ana or '', qid))
    return len(hit), [(h[0], h[1]) for h in hit]
