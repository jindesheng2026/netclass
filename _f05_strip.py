# -*- coding: utf-8 -*-
"""D439: 装饰行切除器（草稿 + 抽样自检）"""
import re
import sqlite3
import collections

MARK = u'（(?:学生版|解析版|教师版|答案版)）'
KW = re.compile(u'(测试|练习|讲义|复习|试卷|专题|题型|章|节|期末|期中|必刷|大通关|大题型|考点|卷|讲|训练|同步|提分|押题|真题|模拟)')
PUNCT = u'。？！」”…'
IMG = re.compile(u'【(?:IMG|FIG):[^】]*】')
ARROW = re.compile(u'👉')
EXTRA = re.compile(u'(主题[一二三四五六七八九十]?|第[一二三四五六七八九十百]+[章讲节]|[ABCD]\s*基础过关练|基础过关练|能力提升练|综合拓展练)')

def seg_start(s, end):
    """从 marker 结尾往前找段首"""
    lo = 0
    for m in IMG.finditer(s):
        if m.end() <= end:
            lo = max(lo, m.end())
    nl = s.rfind('\n', 0, end)
    lo = max(lo, nl + 1)
    sp = max(s.rfind(' ', 0, end), s.rfind(u'\u3000', 0, end))
    lo = max(lo, sp + 1)
    for ch in PUNCT:
        p = s.rfind(ch, 0, end)
        if p >= 0:
            lo = max(lo, p + 1)
    # 往前吞掉标题前缀词
    while True:
        head = s[lo:end]
        m = re.match(u'(\s*(?:【[^】]{1,10}】|主题[一二三四五六七八九十]?|第[一二三四五六七八九十百]+章?讲?|测试|练习|讲义|复习|[A-Z]\s*基础过关练|基础过关练)\s*)+', head)
        if m and m.end() > 0:
            break
        # 段首若是分隔符，再退一步
        prev = s.rfind(u' ', lo - 1, lo)
        break
    return lo

def strip_decoration(stem, verbose=False):
    s = stem
    # 1) 👉 标签：砍到行尾或下一张图之前
    while True:
        m = ARROW.search(s)
        if not m:
            break
        i = m.start()
        nxt = min([x for x in (s.find('\n', i), s.find(u'【IMG:', i), s.find(u'【FIG:', i)) if x >= 0] or [len(s)])
        s = s[:i] + s[nxt:]
    # 2) 版别后缀段
    hits = 0
    for _ in range(6):
        ms = list(re.finditer(MARK, s))
        if not ms:
            break
        m = ms[-1]
        a = seg_start(s, m.start())
        cand = s[a:m.end()]
        ok = (len(cand) <= 46 and KW.search(cand) and not re.search(u'[。？！]', cand))
        if not ok:
            # 缩到最近空格
            sp = max(s.rfind(' ', a, m.start()), s.rfind(u'\u3000', a, m.start()))
            if sp > a:
                a = sp + 1
                cand = s[a:m.end()]
                ok = (len(cand) <= 46 and KW.search(cand) and not re.search(u'[。？！]', cand))
        if not ok:
            break
        if verbose:
            print('   剔除[%s]' % cand)
        s = s[:a].rstrip() + s[m.end():].lstrip() if s[m.end():m.end() + 1] not in ('', ' ') else s[:a].rstrip() + ' ' + s[m.end():].lstrip()
        hits += 1
    return s.strip(), hits

if __name__ == '__main__':
    con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute('PRAGMA busy_timeout=900000')
    rows = cur.execute("""select id,stem from questions where stem like '%（学生版）%'
                          or stem like '%（解析版）%' or stem like '%👉%'""").fetchall()
    print('候选', len(rows))
    changed = 0
    for r in rows[:40]:
        new, n = strip_decoration(r['stem'], verbose=True)
        if new != r['stem']:
            changed += 1
            print(' #%s\n  旧尾: %s\n  新尾: %s' % (r['id'], r['stem'][-90:].replace('\n', '⏎'),
                                                 new[-90:].replace('\n', '⏎')))
    print('样例改动', changed)
    con.close()
