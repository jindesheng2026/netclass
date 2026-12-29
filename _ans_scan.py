# -*- coding: utf-8 -*-
u"""扫描：题干混入答案段（【解析】【答案】【详解】【分析】【点评】解：答：…）"""
import sqlite3, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)

MARK = re.compile(u'【\\s*(解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】|'
                  u'(?:^|\\n)\\s*(?:解析|解答|答案|详解|分析|点评)\\s*[：:]|'
                  u'(?:^|\\n)\\s*(?:解|答)\\s*[：:]')
HEAD = re.compile(u'^(?:【\\s*(?:解析|答案|详解|分析|点评|解答)\\s*】|(?:解析|解答|答案|详解)[：:])')
STOP = re.compile(u'【\\s*(解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】|'
                  u'(?:^|\\n)\\s*(?:解析|解答|答案|详解|分析|点评)\\s*[：:]|'
                  u'(?:^|\\n)\\s*(?:解|答)\\s*[：:]')

rows = c.execute("SELECT id, resource_id, stem, answer, has_answer, pickable FROM questions").fetchall()
tot = len(rows)
hit = []
for qid, rid, stem, ans, ha, pick in rows:
    s = stem or u''
    m = MARK.search(s)
    if not m:
        continue
    pos = m.start()
    hit.append((qid, rid, s, ans, ha, pick, pos, len(s)))
print(u'全库题 %d，题干含答案标记 %d（%.1f%%）' % (tot, len(hit), 100.0 * len(hit) / max(1, tot)))
byname = collections.Counter()
for h in hit:
    m = MARK.search(h[2])
    byname[m.group(0)[:6].strip()] += 1
for k, v in byname.most_common(10):
    print(u'  %-10s %d' % (k, v))
A = [h for h in hit if h[6] >= 8]          # 前面还有内容 → 题干后接答案段
B = [h for h in hit if h[6] < 8]           # 整题就是答案段
print(u'形态A（题干+混入答案段） %d 题 / %d 卷' % (len(A), len(set(h[1] for h in A))))
print(u'形态B（整题即答案段）     %d 题 / %d 卷' % (len(B), len(set(h[1] for h in B))))
print(u'其中在池：A %d 题，B %d 题；已有答案：A %d 题，B %d 题' % (
    sum(1 for h in A if h[5]), sum(1 for h in B if h[5]),
    sum(1 for h in A if h[4]), sum(1 for h in B if h[4])))
print(u'\n形态A 样例：')
for h in A[:6]:
    print(u'  #%d 卷%d stem=%r' % (h[0], h[1], h[2][:150]))
print(u'\n形态B 样例：')
for h in B[:6]:
    print(u'  #%d 卷%d stem=%r' % (h[0], h[1], h[2][:110]))
