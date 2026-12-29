# -*- coding: utf-8 -*-
r"""D439: 装饰行切除器 v2（含标题前缀吞并 / 组别行清理）+ 抽样自检"""
import re
import random
import sqlite3

MARK = u'（(?:学生版|解析版|教师版|答案版)）'
KW = re.compile(u'(测试|练习|讲义|复习|试卷|专题|题型|章|节|期末|期中|必刷|大通关|大题型|考点|卷|讲|训练|同步|提分|押题|真题|模拟)')
PUNCT = u'。？！」”…'
IMG = re.compile(u'【(?:IMG|FIG):[^】]*】')
ARROW = re.compile(u'👉')
TITLE_HEAD = re.compile(u'^(?:【[^】]{1,10}】|主题[一二三四五六七八九十]?\s*(?:测试|练习|讲义|复习)?|第[一二三四五六七八九十百]+[章讲节]|[A-Z]\s*(?:基础过关练|能力提升练)|基础过关练|能力提升练|综合拓展练)$')
GROUP_TAIL = re.compile(u'^\s*(?:[A-Z]\s*)?(?:基础过关练|能力提升练|综合拓展练|培优|提升)[^\n]{0,6}')

def token_before(s, a):
    """a 之前的那个空格分隔 token 的起点（若 a 前就是行首/串首则 -1）"""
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

def esc(a, end, cand):
    return len(cand) <= 46 and KW.search(cand) and not re.search(u'[。？！]', cand)

def strip_decoration(stem, verbose=False):
    s = stem
    notes = []
    while True:
        m = ARROW.search(s)
        if not m:
            break
        i = m.start()
        nxt = min([x for x in (s.find('\n', i), s.find(u'【IMG:', i), s.find(u'【FIG:', i)) if x >= 0] or [len(s)])
        notes.append('👉' + s[i:nxt][:26])
        s = s[:i] + s[nxt:]
    for _ in range(8):
        ms = list(re.finditer(MARK, s))
        if not ms:
            break
        m = ms[-1]
        a = seg_start(s, m.start())
        cand = s[a:m.end()]
        if not esc(a, m.end(), cand):
            sp = max(s.rfind(' ', a, m.start()), s.rfind(u'\u3000', a, m.start()))
            if sp >= a:
                a = sp + 1
                cand = s[a:m.end()]
        if not esc(a, m.end(), cand):
            break
        # 吞并紧跟其前的标题前缀 token（第十章 / 主题二测试 / 【人教】…）
        while True:
            t = token_before(s, a)
            if t < 0:
                break
            tok = s[t:a].strip()
            if tok and TITLE_HEAD.match(tok) and a - t <= 14:
                a = t
                cand = s[a:m.end()]
                continue
            break
        notes.append(cand)
        left = s[:a].rstrip()
        right = s[m.end():].lstrip()
        s = (left + ' ' + right).strip() if (left and right) else (left or right)
    # 组别行（A 基础过关练）落在行尾
    while True:
        tail = s.rsplit('\n', 1)[-1]
        mm = GROUP_TAIL.match(tail)
        if mm and len(tail) - mm.end() <= 3:
            s = s[:len(s) - len(tail)].rstrip('\n ').strip()
            continue
        break
    return s, notes

if __name__ == '__main__':
    con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute('PRAGMA busy_timeout=900000')
    rows = cur.execute("""select id,stem from questions where stem like '%（学生版）%'
                          or stem like '%（解析版）%' or stem like '%👉%'""").fetchall()
    pool = []
    nogood = []
    for r in rows:
        new, notes = strip_decoration(r['stem'])
        if new != r['stem']:
            pool.append((r['id'], r['stem'], new, notes))
        else:
            nogood.append((r['id'], r['stem']))
    print('候选 %d，可改 %d，未改 %d' % (len(rows), len(pool), len(nogood)))
    random.seed(7)
    for qid, old, new, notes in random.sample(pool, min(18, len(pool))):
        print('--- #%s  剔除%s' % (qid, notes))
        print('  旧: %s' % old[:150].replace('\n', '⏎'))
        print('  新: %s' % new[:150].replace('\n', '⏎'))
    print('\n未改抽样 6：')
    for qid, s in random.sample(nogood, min(6, len(nogood))):
        print('  #%s %s' % (qid, s[-100:].replace('\n', '⏎')))
    con.close()
