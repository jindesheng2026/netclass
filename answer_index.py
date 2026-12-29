# -*- coding: utf-8 -*-
"""同目录答案卷索引：从“含答案/解析/教师版/详解”文件里按题号抽答案"""
import os
import re
import json

import textkit
from normalize import paper_name_key as _key

KW = ('答案', '解析', '教师', '详解', '参考答案')
EXT_OK = ('.doc', '.docx')
NUM = r'(\d{1,2})\s*[．.、)）]\s*'
CACHE = {}


def _strip(name):
    s = os.path.splitext(os.path.basename(name))[0]
    s = re.sub(r'[（(][^）)]*[）)]', '', s)
    return s.strip()


def _sim(a, b):
    import difflib
    return difflib.SequenceMatcher(None, a, b).ratio()


def siblings(path, limit=2):
    """同目录下与本卷同源（名称高度相似）的答案类文件"""
    d = os.path.dirname(path)
    me = os.path.basename(path)
    key = _key(me)
    if len(key) < 6:
        return []
    out = []
    try:
        names = os.listdir(d)
    except Exception:
        return []
    for fn in names:
        if fn == me:
            continue
        ext = os.path.splitext(fn)[1].lower()
        if ext not in EXT_OK:
            continue
        if not any(k in fn for k in KW):
            continue
        k2 = _key(fn)
        if len(k2) < 6:
            continue
        if _sim(key, k2) < 0.82:
            continue
        out.append(os.path.join(d, fn))
    # 优先 docx（免 Word 转换），其次教师版/解析版
    out.sort(key=lambda p: (0 if p.lower().endswith('.docx') else 1,
                            0 if '教师' in p else 1 if '解析' in p else 2))
    return out[:limit]


def answer_map(path):
    """从答案文件抽 seq -> answer（也返回 seq -> 题干片段）"""
    if path in CACHE:
        return CACHE[path]
    res = {'ans': {}, 'stem': {}}
    try:
        lines, _ = textkit.extract_text_lines(path, None, 'x')
    except Exception:
        CACHE[path] = res
        return res
    text = '\n'.join(lines)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    # 1) 答案表格型：1．C 2．A ...
    for m in re.finditer(NUM + r'([A-DＡ-Ｄ])(?![A-Za-z0-9])', text):
        n = int(m.group(1))
        res['ans'].setdefault(n, m.group(2).upper())
    # 2) 判断题：1．√ / 1．对
    for m in re.finditer(NUM + r'(√|×|对|错|正确|错误)', text):
        n = int(m.group(1))
        v = m.group(2)
        res['ans'].setdefault(n, '对' if v in ('√', '对', '正确') else '错')
    # 3) 逐题块：N．题干…【答案】X  /  故答案为…  /  故选X
    blocks = []
    idx = [(m.start(), m.end(), int(m.group(1))) for m in re.finditer(r'(?m)^\s*' + NUM, text)]
    for k, (s, e, n) in enumerate(idx):
        end = idx[k + 1][0] if k + 1 < len(idx) else len(text)
        body = text[e:end]
        res['stem'].setdefault(n, re.sub(r'\s+', '', body)[:20])
        if n in res['ans'] and not res['ans'][n]:
            continue
        a = ''
        m = re.search(r'【答案】\s*([^\s【]{1,60})', body)
        if m:
            a = m.group(1)
        if not a:
            m = re.search(r'(?:故选|应选|答案选)\s*[:：]?\s*([A-DＡ-Ｄ])', body)
            if m:
                a = m.group(1).upper()
        if not a:
            m = re.search(r'(?:故答案为|答案为|答案)\s*[:：]\s*([^\s。；]{1,60})', body)
            if m:
                a = m.group(1)
        if a:
            a = a.strip(' 。．；;，,')
            res['ans'][n] = a
    CACHE[path] = res
    return res


def answers_for(path, target_qs):
    """给目标卷的题目找答案：按题干前缀对齐；命中率太低说明不是同源卷，整份弃用"""
    out = {}
    sibs = siblings(path)
    targets = [q for q in target_qs if not (q.get('answer') or '').strip()]
    if not sibs or not targets:
        return out, []
    used = []
    for p in sibs:
        mp = answer_map(p)
        if not mp['ans']:
            continue
        by_stem = {}
        for n, st in mp['stem'].items():
            k = re.sub(r'\s+', '', st)
            if len(k) >= 8 and n in mp['ans']:
                by_stem.setdefault(k[:12], n)
        got = {}
        for q in targets:
            key = re.sub(r'\s+', '', q.get('stem') or '')
            num = by_stem.get(key[:12])
            a = mp['ans'].get(num) if num is not None else None
            if not a:
                # 题号兜底：题干前 8 字相同也算
                n = q.get('seq')
                a = mp['ans'].get(n)
                st = re.sub(r'\s+', '', mp['stem'].get(n) or '')
                if a and not (st and key and st[:8] == key[:8]):
                    a = None
            if a:
                got[q['seq']] = a if len(a) <= 400 else a[:400]
        # 命中太少：多半是同名不同卷，丢弃
        if len(got) < max(3, int(0.25 * len(targets))):
            continue
        for k, v in got.items():
            out.setdefault(k, v)
        used.append(p)
    return out, used


