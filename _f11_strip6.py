# -*- coding: utf-8 -*-
r"""D439 装饰行切除器 v6（终版候选）

规则：
- 👉 标签：砍到行尾 / 下一张图之前；
- 版别后缀（学生版/解析版/教师版/答案版）：
  * 整行模式：marker 所在行段短（≤52 字）、含标题词、无句末标点且不含空括号 → 整段删除；
  * token 模式：从 marker 往回吃「标题 token」（专题04 / 第16讲 / 11.2.1 / 大题型 / 考点 …），
    允许紧跟 1~2 个汉字短题名 token，候选整体含标题词才动手；
- 删除区必须括号成对，删完 stem 不能太短（≥12 字、≥3 个汉字）；
- 行尾组别行（A 基础过关练）一并清掉。
"""
import re
import sys
import random
import sqlite3

MARK = u'（(?:学生版|解析版|教师版|答案版)）'
KW = re.compile(u'(测试|练习|讲义|复习|预习|试卷|专题|题型|章|节|期末|期中|必刷|大通关|大题型|考点|卷|讲|训练|同步|提分|押题|真题|模拟|清单|重难点|模型|突破)')
IMG = re.compile(u'【(?:IMG|FIG):[^】]*】')
ARROW = re.compile(u'👉')
NUMTOK = re.compile(u'\d+(?:\.\d+){0,3}(?:[~\-]\d+(?:\.\d+)*)?')
TITLE_TOK = re.compile(u'^(?:【[^】]{1,10}】|主题[一二三四五六七八九十]?\s*(?:测试|练习|讲义|复习|同步)?|专题\\s*\\d{0,3}?|第\s*\d*\s*[章讲节]?|第[一二三四五六七八九十百]+\s*[章讲节]|'
                      u'大题型|考点|大考点|考点训练|题型[一二三四五六七八九十]?|讲|章|节|分层练习|章节复习|重难点|难点与解题模型|清单|'
                      u'预习|复习|练习|讲义|同步|单元|模块|测试|训练|类型|突破|题|练)$')
HEADWORD = re.compile(u'^(?:分层练习|章节复习|综合测试|测试|练习|讲义|训练|题型|考点|考点训练|清单|重难点|突破|专题)')
CJKWORD = re.compile(u'^[\u4e00-\u9fff·、A-Za-z]{1,14}$')
GROUP_TAIL = re.compile(u'^\s*(?:[A-Z]\s*)?(?:基础过关练|能力提升练|综合拓展练|培优|提升)[^\n]{0,6}')
HALFP = re.compile(u'[（(]\s*[\d\-—. ]{0,6}$')
DANGLE = re.compile(u'[ \u3000]*(?:第|专题|练习|讲义|预习|复习|讲|章|节|\d+)$')
SECNUM = re.compile(u'[ \u3000]*(?:页)?[ \u3000]*(?:^|[\n。？！）】])[ \u3000]*\d+(?:\.\d+){1,2}[ \u3000]*[\u4e00-\u9fff·、A-Za-z]{1,14}$')
CJK = re.compile(u'[\u4e00-\u9fff]')

def too_short(s):
    t = re.sub(u'【(?:IMG|FIG):[^】]*】', '', s).strip()
    return len(t) < 12 or len(CJK.findall(t)) < 3

def balanced(t):
    return t.count(u'（') == t.count(u'）') and t.count('(') == t.count(')')

def is_title_span(t):
    return (len(t) <= 52 and bool(KW.search(t)) and not re.search(u'[。？！]', t)
            and not re.search(u'（\s*）', t) and balanced(t))

def line_span(s, i, j):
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

def close_group(s, a):
    j = a - 1
    while j >= 0 and s[j] in (' ', u'\u3000'):
        j -= 1
    if j >= 0 and s[j] == u'】':
        k = s.rfind(u'【', 0, j)
        if k >= 0:
            return k
    return a

def tidy_left(left):
    m2 = DANGLE.search(left)
    if m2 and m2.start() > 0 and len(left) - m2.start() <= 8:
        left = left[:m2.start()].rstrip()
    m3 = SECNUM.search(left)
    if m3 and m3.start() > 0:
        left = left[:m3.start()].rstrip()
    mh = HALFP.search(left)
    if mh:
        left = left[:mh.start()].rstrip()
    return left

def join(left, right):
    if left and right:
        sep = '' if left.endswith(('。', '？', '！', '）')) else ' '
        return left + sep + right
    return (left or right).strip()

def strip_decoration(stem):
    s = stem
    notes = []
    changed = False
    while True:
        m = ARROW.search(s)
        if not m:
            break
        i = m.start()
        nxt = min([x for x in (s.find('\n', i), s.find(u'【IMG:', i), s.find(u'【FIG:', i)) if x >= 0] or [len(s)])
        s2 = join(s[:i].rstrip(), s[nxt:].lstrip())
        if too_short(s2):
            break
        notes.append(u'👉' + s[i:nxt][:22])
        s = s2
        changed = True
    for _ in range(10):
        ms = list(re.finditer(MARK, s))
        if not ms:
            break
        m = ms[-1]
        a, b = line_span(s, m.start(), m.end())
        if is_title_span(s[a:b]):
            s2 = join(tidy_left(s[:a].rstrip()), s[b:].lstrip())
            if too_short(s2):
                break
            notes.append(u'行:' + s[a:b].strip()[:28])
            s = s2
            changed = True
            continue
        # token 模式
        a2 = a
        for ch in (u' ', u'\u3000', u'。', u'？', u'！', u'」', u'”', u'…'):
            p = s.rfind(ch, a, m.start())
            if p >= 0:
                a2 = max(a2, p + 1)
        a2 = close_group(s, a2)
        cjk = 0
        while True:
            t = token_before(s, a2)
            if t < 0 or a2 - t > 30 or a2 - t <= 0:
                break
            tok = s[t:a2].strip()
            if not tok:
                break
            head = s[a2:m.end()]
            if TITLE_TOK.match(tok) or NUMTOK.match(tok):
                a2 = t
                continue
            if (CJKWORD.match(tok) and cjk < 2 and HEADWORD.match(head.strip())):
                cjk += 1
                a2 = t
                continue
            break
        a2 = close_group(s, a2)
        cand = s[a2:m.end()]
        if not (len(cand) <= 48 and KW.search(cand) and not re.search(u'[。？！]', cand) and balanced(cand)):
            break
        left = tidy_left(s[:a2].rstrip())
        s2 = join(left, s[m.end():].lstrip())
        if too_short(s2):
            break
        notes.append(cand.strip()[:28])
        s = s2
        changed = True
    while True:
        tail = s.rsplit('\n', 1)[-1]
        mm = GROUP_TAIL.match(tail)
        if mm and len(tail) - mm.end() <= 3:
            s2 = join(s[:len(s) - len(tail)].rstrip(), '')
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
    ids = [1900569, 1890211, 2135799, 2138194, 1664754, 1662027]
    for qid in ids:
        st = cur.execute('select stem from questions where id=?', (qid,)).fetchone()['stem']
        new, notes, ch = strip_decoration(st)
        print('#%s %s' % (qid, notes))
        print('  新: %s' % new[-150:].replace('\n', '⏎'))
    rows = cur.execute("""select id,stem from questions where stem like '%（学生版）%'
                          or stem like '%（解析版）%' or stem like '%👉%'""").fetchall()
    pool, nogood = [], []
    for r in rows:
        new, notes, ch = strip_decoration(r['stem'])
        (pool if ch else nogood).append((r['id'], r['stem'], new, notes))
    print('\n候选 %d，可改 %d，未改 %d' % (len(rows), len(pool), len(nogood)))
    random.seed(31)
    for qid, old, new, notes in random.sample(pool, min(14, len(pool))):
        print('--- #%s %s' % (qid, notes))
        print('  旧: %s' % old[-110:].replace('\n', '⏎'))
        print('  新: %s' % new[-110:].replace('\n', '⏎'))
    con.close()

