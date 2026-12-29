# -*- coding: utf-8 -*-
r"""D439 装饰行切除器 v3：含标题前缀、半括号残尾、最小长度护栏"""
import re
import random
import sqlite3

MARK = u'（(?:学生版|解析版|教师版|答案版)）'
KW = re.compile(u'(测试|练习|讲义|复习|试卷|专题|题型|章|节|期末|期中|必刷|大通关|大题型|考点|卷|讲|训练|同步|提分|押题|真题|模拟)')
IMG = re.compile(u'【(?:IMG|FIG):[^】]*】')
ARROW = re.compile(u'👉')
TITLE_HEAD = re.compile(u'^(?:【[^】]{1,10}】|主题[一二三四五六七八九十]?\s*(?:测试|练习|讲义|复习)?|专题\s*\d+|第\s*\d+\s*[章讲节]|第[一二三四五六七八九十百]+\s*[章讲节]|'
                      u'[A-Z]\s*(?:基础过关练|能力提升练)|基础过关练|能力提升练|综合拓展练|同步|章节复习)$')
GROUP_TAIL = re.compile(u'^\s*(?:[A-Z]\s*)?(?:基础过关练|能力提升练|综合拓展练|培优|提升)[^\n]{0,6}')
HALFP = re.compile(u'[（(]\s*[\d\-—. ]{0,8}$')
CJK = re.compile(u'[\u4e00-\u9fff]')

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

def seg_start(s, end):
    lo = 0
    for m in IMG.finditer(s):
        if m.end() <= end:
            lo = max(lo, m.end())
    nl = s.rfind('\n', 0, end)
    lo = max(lo, nl + 1)
    for ch in (u' ', u'\u3000', u'。', u'？', u'！', u'」', u'”', u'…'):
        p = s.rfind(ch, 0, end)
        if p >= 0:
            lo = max(lo, p + 1)
    return lo

def esc(cand):
    return len(cand) <= 46 and bool(KW.search(cand)) and not re.search(u'[。？！]', cand)

def too_short(s):
    t = re.sub(u'【(?:IMG|FIG):[^】]*】', '', s).strip()
    return len(t) < 12 or len(CJK.findall(t)) < 3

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
        s2 = (s[:i].rstrip() + ' ' + s[nxt:].lstrip()).strip() if s[nxt:].strip() else s[:i].rstrip()
        if too_short(s2):
            break
        notes.append(u'👉' + s[i:nxt][:24])
        s = s2
        changed = True
    for _ in range(8):
        ms = list(re.finditer(MARK, s))
        if not ms:
            break
        m = ms[-1]
        a = seg_start(s, m.start())
        if not esc(s[a:m.end()]):
            sp = max(s.rfind(' ', a, m.start()), s.rfind(u'\u3000', a, m.start()))
            if sp >= a:
                a = sp + 1
        if not esc(s[a:m.end()]):
            break
        while True:
            t = token_before(s, a)
            if t < 0 or a - t > 14:
                break
            tok = s[t:a].strip()
            if tok and TITLE_HEAD.match(tok):
                a = t
                continue
            break
        cand = s[a:m.end()]
        left = s[:a].rstrip()
        mh = HALFP.search(left)
        if mh:
            left = left[:mh.start()].rstrip()
        right = s[m.end():].lstrip()
        s2 = (left + ' ' + right).strip() if (left and right) else (left or right)
        if too_short(s2):
            break
        notes.append(cand)
        s = s2
        changed = True
    # 组别行（A 基础过关练）
    while True:
        tail = s.rsplit('\n', 1)[-1]
        mm = GROUP_TAIL.match(tail)
        if mm and len(tail) - mm.end() <= 3:
            s2 = s[:len(s) - len(tail)].rstrip('\n ').strip()
            if too_short(s2):
                break
            s = s2
            notes.append(u'组别行')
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
    random.seed(11)
    for qid, old, new, notes in random.sample(pool, min(16, len(pool))):
        print('--- #%s %s' % (qid, notes))
        print('  旧: %s' % old[-140:].replace('\n', '⏎'))
        print('  新: %s' % new[-140:].replace('\n', '⏎'))
    print('\n未改 8：')
    for qid, s, _, _ in random.sample(nogood, min(8, len(nogood))):
        print('  #%s %s' % (qid, s[-110:].replace('\n', '⏎')))
    con.close()
