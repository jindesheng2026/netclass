# -*- coding: utf-8 -*-
r"""D439 装饰行切除器 v4：整行模式优先，空格 token 兜底"""
import re
import random
import sqlite3

MARK = u'（(?:学生版|解析版|教师版|答案版)）'
KW = re.compile(u'(测试|练习|讲义|复习|试卷|专题|题型|章|节|期末|期中|必刷|大通关|大题型|考点|卷|讲|训练|同步|提分|押题|真题|模拟|数据|函数|方程|图形|实数)')
IMG = re.compile(u'【(?:IMG|FIG):[^】]*】')
ARROW = re.compile(u'👉')
TITLE_TOK = re.compile(u'^(?:【[^】]{1,10}】|主题[一二三四五六七八九十]?\s*(?:测试|练习|讲义|复习|同步)?|专题\s*\d+|第\s*\d+\s*[章讲节]|第[一二三四五六七八九十百]+\s*[章讲节]|'
                     u'\d+(?:\.\d+){0,2}[~\-]?\d*(?:\.\d+)*|大题型|考点|大考点|题型[一二三四五六七八九十]?|'
                     u'[A-Z]\s*(?:基础过关练|能力提升练)|基础过关练|能力提升练|综合拓展练|分层练习|章节复习|考点训练|类型|训练)$')
GROUP_TAIL = re.compile(u'^\s*(?:[A-Z]\s*)?(?:基础过关练|能力提升练|综合拓展练|培优|提升)[^\n]{0,6}')
HALFP = re.compile(u'[（(]\s*[\d\-—. ]{0,8}$')
CJK = re.compile(u'[\u4e00-\u9fff]')

def too_short(s):
    t = re.sub(u'【(?:IMG|FIG):[^】]*】', '', s).strip()
    return len(t) < 12 or len(CJK.findall(t)) < 3

def is_title_span(t):
    return (len(t) <= 50 and bool(KW.search(t)) and not re.search(u'[。？！]', t)
            and not re.search(u'（\s*）', t))

def line_span(s, i, j):
    """marker 所在的行段（以 \n 与图片标记为界）"""
    a = 0
    for m in IMG.finditer(s):
        if m.end() <= i:
            a = max(a, m.end())
    a = max(a, s.rfind('\n', 0, i) + 1)
    b = len(s)
    for x in (s.find('\n', j), s.find(u'【IMG:', j), s.find(u'【FIG:', j)):
        if x >= 0:
            b = min(b, x)
    return a, b

def token_before(s, a):
    j = a - 1
    while j >= 0 and s[j] in (' ', u'\u3000'):
        j -= 1
    if j < 0:
        return -1
    k = j
    while k >= 0 and s[k] not in (' ', u'\u3000', '\n'):
        k -= 1
    return k + 1

def cut(s, a, b):
    left = s[:a].rstrip()
    mh = HALFP.search(left)
    if mh:
        left = left[:mh.start()].rstrip()
    right = s[b:].lstrip()
    if left and right:
        return left + ('' if left.endswith(('。', '？', '！', '）')) else ' ') + right
    return (left or right).strip()

def strip_decoration(stem):
    s = stem
    notes = []
    changed = False
    # 1) 👉
    while True:
        m = ARROW.search(s)
        if not m:
            break
        i = m.start()
        _, b = line_span(s, i, m.end())
        nxt = min([x for x in (s.find('\n', i), s.find(u'【IMG:', i), s.find(u'【FIG:', i)) if x >= 0] or [len(s)])
        s2 = cut(s, i, nxt)
        if too_short(s2):
            break
        notes.append(u'👉' + s[i:nxt][:24])
        s = s2
        changed = True
    # 2) 版别后缀
    for _ in range(10):
        ms = list(re.finditer(MARK, s))
        if not ms:
            break
        m = ms[-1]
        a, b = line_span(s, m.start(), m.end())
        span = s[a:b]
        if is_title_span(span):
            s2 = cut(s, a, b)
            if too_short(s2):
                break
            notes.append(u'行:' + span.strip()[:30])
            s = s2
            changed = True
            continue
        # 兜底：空格 token
        a2 = a
        for ch in (u' ', u'\u3000', u'。', u'？', u'！', u'」', u'”', u'…'):
            p = s.rfind(ch, a, m.start())
            if p >= 0:
                a2 = max(a2, p + 1)
        cand = s[a2:m.end()]
        if not (len(cand) <= 46 and KW.search(cand) and not re.search(u'[。？！]', cand)):
            break
        while True:
            t = token_before(s, a2)
            if t < a2 - 14 or t < 0:
                break
            tok = s[t:a2].strip()
            if tok and TITLE_TOK.match(tok):
                a2 = t
                continue
            break
        s2 = cut(s, a2, m.end())
        if too_short(s2):
            break
        notes.append(s[a2:m.end()].strip()[:30])
        s = s2
        changed = True
    # 3) 组别行
    while True:
        tail = s.rsplit('\n', 1)[-1]
        mm = GROUP_TAIL.match(tail)
        if mm and len(tail) - mm.end() <= 3:
            s2 = s[:len(s) - len(tail)].rstrip('\n ').strip()
            if too_short(s2):
                break
            s = s2
            notes.append(u'组别行')
            changed = True
            continue
        break
    return s, notes, changed

if __name__ == '__main__':
    con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute('PRAGMA busy_timeout=900000')
    rows = cur.execute("""select id,stem from questions where stem like '%（学生版）%'
                          or stem like '%（解析版）%' or stem like '%👉%'""").fetchall()
    pool, nogood = [], []
    for r in rows:
        new, notes, ch = strip_decoration(r['stem'])
        (pool if ch else nogood).append((r['id'], r['stem'], new, notes))
    print('候选 %d，可改 %d，未改 %d' % (len(rows), len(pool), len(nogood)))
    random.seed(13)
    for qid, old, new, notes in random.sample(pool, min(18, len(pool))):
        print('--- #%s %s' % (qid, notes))
        print('  旧: %s' % old[-130:].replace('\n', '⏎'))
        print('  新: %s' % new[-130:].replace('\n', '⏎'))
    print('\n未改 8：')
    for qid, s, _, _ in random.sample(nogood, min(8, len(nogood))):
        print('  #%s %s' % (qid, s[-110:].replace('\n', '⏎')))
    con.close()
