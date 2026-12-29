# -*- coding: utf-8 -*-
"""独立答案文件解析器：只吃纯答案文件（答案版/参考答案），产出 {题号: 答案}。

覆盖四类真实版式（均来自深圳各区真题答案文件）：
  1. 区间连排：1-5  A  B  B  C  B    6-10  A  A  C  B  B
  2. 空格序列：1 D 2 C 3 A 4 C 5 B
  3. 点号逐题：1. A(下一行起是解析) / 61. plays  62. for
  4. 行首单题：71. Here is a photo of my family.
"""
import re

RANGE = re.compile(r'(?<![\d\-－—–])(\d{1,2})\s*[\-－—–~～至]\s*(\d{1,2})(?!\d)')
DOT = re.compile(r'^\s*(\d{1,2})\s*[.、．]\s*(?![.．\d])\s*(.+)$')
SEQ = re.compile(r'(?<![\d.])(\d{1,2})\s+(?:[.、．]\s*)?([A-EＡ-Ｅ])(?=\s|$)')
SPLIT_MULTI = re.compile(r'(?=(?:^|\s)\d{1,2}\s*[.、．](?!\d))')
NOISE = re.compile(r'^(?:解析|分析|详解|解答|点评|标注|点睛|考点|思路|答案|【)')
TAIL = re.compile(r'(?:解析|分析|详解|解答|点评|标注|点睛|考点|思路)\s*[:：]')


def _clean(v):
    v = TAIL.split(v)[0]
    v = re.sub(r'^[【(]?\s*答案[】)]?\s*[:：]?\s*', '', v.strip())
    v = re.sub(r'\s{2,}', ' ', v).strip(' 　.。、，,;；:：')
    if not re.sub(r'[\s．.。、，,;；:：()（）\-—－]', '', v):
        return ''
    return v


def _tokenize(seg):
    """区间后面的答案串切成单题答案：字母/单词用空白切，含空格的长句整体算一个"""
    seg = seg.strip()
    if not seg:
        return []
    return [t for t in re.split(r'\s{1,}', seg) if t]


def parse_answer_text(lines):
    """返回 (answers: dict{int: str}, how: dict{int: 'range'/'dot'/'seq'/'line'})"""
    ans = {}
    how = {}
    # 去掉纯标记行（【答案】/参考答案：），保留内容行
    body = []
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if re.fullmatch(r'[【\[]?\s*(?:参考)?答案(?:与解析|与试题解析)?\s*[】\]]?[：:]?', s):
            continue
        body.append(s)

    for s in body:
        # ---- 1. 区间连排（一行可有多个区间）----
        ms = list(RANGE.finditer(s))
        if ms:
            for k, m in enumerate(ms):
                lo, hi = int(m.group(1)), int(m.group(2))
                seg = s[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(s)]
                toks = _tokenize(seg)
                n = hi - lo + 1
                if 1 <= n <= 30 and len(toks) == n:
                    for i, t in enumerate(toks):
                        num = lo + i
                        v = _clean(t)
                        if v and num not in ans:
                            ans[num] = v
                            how[num] = 'range'
                elif 1 <= n <= 30 and toks and len(toks) % n == 0:
                    # 每题答案被切成多 token（如英文短语）：按 token 数均分
                    step = len(toks) // n
                    for i in range(n):
                        v = _clean(' '.join(toks[i * step:(i + 1) * step]))
                        if v and (lo + i) not in ans:
                            ans[lo + i] = v
                            how[lo + i] = 'range'
            continue

        # ---- 2. 点号逐题（一行内可能多题）----
        parts = SPLIT_MULTI.split(s)
        got = False
        for p in parts:
            m = DOT.match(p)
            if not m:
                continue
            num = int(m.group(1))
            v = _clean(m.group(2))
            if not v or NOISE.match(v):
                continue
            if num not in ans:
                ans[num] = v
                how[num] = 'dot'
                got = True
        if got:
            continue

        # ---- 3. 空格序列：1 D 2 C 3 A ----
        hits = list(SEQ.finditer(s))
        if len(hits) >= 2:
            for m in hits:
                num = int(m.group(1))
                v = m.group(2).upper().replace('Ａ', 'A').replace('Ｂ', 'B')\
                    .replace('Ｃ', 'C').replace('Ｄ', 'D').replace('Ｅ', 'E')
                if num not in ans:
                    ans[num] = v
                    how[num] = 'seq'
            continue

        # ---- 4. 行首「13　画图见解析」这种空格式 ----
        m = re.match(r'^\s*(\d{1,2})\s+(.+)$', s)
        if m and len(hits) <= 1:
            num = int(m.group(1))
            v = _clean(m.group(2))
            if v and not NOISE.match(v) and num not in ans:
                ans[num] = v
                how[num] = 'line'
    return ans, how
