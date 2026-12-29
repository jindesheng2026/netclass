# -*- coding: utf-8 -*-
"""origmatch.py —— 原卷对照的新判据（汉字串命中 + 题号锚定 + 邻居一致性）

用途：替代 origcheck 里那套「汉字集合覆盖率」判据。旧判据对纯公式/纯图题、
以及卷面题号抽不出来的卷一律给 0 覆盖率，误杀成灾（历史 13,436 条「覆盖率 0.00
（卷面题号 None）」）。

新判据分三层，任一层成立即判「对得上」：
  1. seq 锚定 + 汉字串命中：题库 seq 就是卷面题号，取卷面第 seq 题的题块，
     题干里长度 ≥4 的连续汉字片段有 ≥60% 是该块文本的子串（或任一片 ≥8 字命中）
     → ok('seq')。纯公式题另走「数字串命中」：题干里 ≥3 字符的数字/符号串
     有一半以上在该块出现 → ok('num')。
  2. 邻居一致性：seq 在卷面找不到题块，但同卷 seq-1 与 seq+1 都判 ok、且它们的
     卷面题号与 seq 严格相邻（题号差 = seq 差）→ 本题落在两者之间，判 ok('neighbor')。
  3. 纯图/纯公式且无邻居 → miss（留人工）。

另外单独识别一种真错：题干尾部吞了下一题（next 题的题块开头 12 字出现在本题干
里）→ 返回 ('tail_leak', 依据)，供上层转 stem_next_q 处理。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import origcheck as oc          # 复用 paper_blocks / MARK / PAGENO

CJK = re.compile(r'[\u4e00-\u9fa5]')
TAG = re.compile(r'【[^】]{0,200}】')
SCORE = re.compile(r'[（(]\s*\d+\s*分\s*[）)]')
NUMTOK = re.compile(r'[0-9A-Za-z\+\-×÷＝=<>≤≥√²³°/′″.,%]+')


def norm(s):
    """去图标记、去分值、去空白、全角括号统一 —— 只留可比的内容"""
    t = TAG.sub(' ', s or '')
    t = SCORE.sub(' ', t)
    t = re.sub(r'\s+', '', t)
    return t


def han_runs(s, lo=4):
    out, buf = [], []
    for ch in s:
        if CJK.match(ch):
            buf.append(ch)
        else:
            if len(buf) >= lo:
                out.append(''.join(buf))
            buf = []
    if len(buf) >= lo:
        out.append(''.join(buf))
    return out


def num_runs(s, lo=3):
    out = []
    for tok in NUMTOK.findall(s or ''):
        if len(tok) >= lo and re.search(r'\d', tok):
            out.append(tok)
    return out


ALPHA = re.compile(r"[A-Za-z][A-Za-z'’\-]*(?:\s+[A-Za-z][A-Za-z'’\-]*){2,}")


def alpha_runs(s, lo=14):
    """连续英文短语（≥3 个词、去空格后 ≥lo 字符），给英语题用。
    汉语判据对英语题天然失效（han_runs 为空），必须另走这一层。"""
    t = TAG.sub(' ', s or '')
    out = []
    for x in ALPHA.findall(t):
        y = re.sub(r'\s+', ' ', x).strip().lower()
        if len(y.replace(' ', '')) >= lo:
            out.append(y)
    return out


def load_blocks(path, subsup=False):
    """读原卷并切题块；返回 (blocks, 全文)"""
    import textkit
    lines, _imgs = textkit.extract_text_lines(path, None, 'chk', subsup=subsup)
    blocks = oc.paper_blocks(lines)
    full = norm(''.join((l or '') for l in lines))
    return blocks, full


def judge(q, blocks, full=None):
    """返回 (verdict, anchor, note)。verdict: ok / tail_leak / miss"""
    seq = q.get('seq')
    stem = norm(q.get('stem'))
    hr = han_runs(stem)
    nr = num_runs(stem)
    ar = alpha_runs(q.get('stem'))
    b = blocks.get(seq) if isinstance(seq, int) else None
    bt = norm(b['text']) if b else ''

    # 串题：下一题的题块开头出现在本题干中
    if isinstance(seq, int) and (seq + 1) in blocks:
        nxt = norm(blocks[seq + 1]['text'])[:12]
        if len(nxt) >= 8 and nxt in stem:
            return 'tail_leak', 'next_head', nxt[:20]

    if b:
        if hr:
            hit = [r for r in hr if r in bt]
            long_hit = any(len(r) >= 8 for r in hit)
            if long_hit or len(hit) / len(hr) >= 0.6:
                return 'ok', 'seq', '汉字串 %d/%d' % (len(hit), len(hr))
        if nr:
            hitn = [r for r in nr if r in bt]
            if len(hitn) >= max(1, len(nr) // 2):
                return 'ok', 'num', '数字串 %d/%d' % (len(hitn), len(nr))
        if not hr and not nr and len(bt) >= 6:
            return 'ok', 'seq_empty', '题干无文本，题号锚定'
        # 极短题干（「9 的平方根是（）」这类）：汉字太少、数字串又不够长，
        # 用归一化后的前 10 字符直接在该题块里找
        key = stem[:10]
        if len(key) >= 4 and (CJK.search(key) or re.search(r'\d', key)) and key in bt:
            return 'ok', 'short', '短题干命中：%s' % key
        # 英语题：汉字极少，改比英文短语
        if len(hr) <= 2 and ar:
            btl = bt.lower()
            hita = [a for a in ar if a.replace(' ', '') in btl]
            if hita and len(hita) / len(ar) >= 0.5:
                return 'ok', 'alpha_seq', '英文短语 %d/%d' % (len(hita), len(ar))

    # —— 卷面题号与题库 seq 不同源（解析版/合并卷）时，直接在全文里找题面特征 ——
    if full:
        if hr:
            hitf = [r for r in hr if r in full]
            longf = [r for r in hitf if len(r) >= 10]
            if longf or (len(hitf) >= 2 and len(hitf) / len(hr) >= 0.6):
                return 'ok', 'full', '全文汉字串 %d/%d' % (len(hitf), len(hr))
        if nr:
            hitnf = [r for r in nr if r in full]
            if len(hitnf) >= 2 or (len(nr) == 1 and hitnf):
                return 'ok', 'fullnum', '全文数字串 %d/%d' % (len(hitnf), len(nr))
        key = stem[:12]
        if len(key) >= 6 and re.search(r'\d', key) and key in full:
            return 'ok', 'shortfull', '全文短命中：%s' % key
        if len(hr) <= 2 and ar:
            fl = full.lower()
            hitf = [a for a in ar if a.replace(' ', '') in fl]
            if hitf and (len(hitf) >= 2 or len(hitf) / len(ar) >= 0.5):
                return 'ok', 'alpha_full', '全文英文短语 %d/%d' % (len(hitf), len(ar))
    return 'miss', '', '汉字%d串%d' % (len(hr), len(nr))


def fill_by_neighbor(qs, verdict):
    """邻居一致性：verdict = {qid: (verdict, anchor, note, seq)}，就地补充 ok"""
    byseq = {}
    for qid, (v, a, n, seq) in verdict.items():
        if v == 'ok' and isinstance(seq, int):
            byseq[seq] = qid
    add = {}
    for qid, (v, a, n, seq) in verdict.items():
        if v != 'miss' or not isinstance(seq, int):
            continue
        prev = max((s for s in byseq if s < seq), default=None)
        nxt = min((s for s in byseq if s > seq), default=None)
        if prev is None or nxt is None:
            continue
        if nxt - prev == 2 and nxt - seq == 1:          # 正好卡在两张已确认题中间
            add[qid] = ('ok', 'neighbor', 'seq %d 夹在 %d/%d 之间' % (seq, prev, nxt))
    return add