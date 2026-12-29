# -*- coding: utf-8 -*-
"""统计 analysis 里混入标签块（【知识点】/【考点】…）的题量，判断值不值得做规则"""
import sqlite3, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
for kw in (u'【知识点】', u'【考点】', u'【 标注】', u'【解析】'):
    n = c.execute("SELECT COUNT(*) FROM questions WHERE analysis LIKE ?", ('%' + kw + '%',)).fetchone()[0]
    n2 = c.execute("SELECT COUNT(*) FROM questions WHERE analysis LIKE ? AND pickable=1", ('%' + kw + '%',)).fetchone()[0]
    print('%s analysis 中 %d 题（在池 %d）' % (kw, n, n2))
print('-' * 50)
# 解析尾部是否就是标签块（可直接截）
MARK = u'【知识点】|【考点】|【 标注】|【标注】|【难度】|【专题】'
nn = 0
samples = []
for qid, ana in c.execute("SELECT id, analysis FROM questions WHERE analysis LIKE '%【知识点】%' OR analysis LIKE '%【考点】%' LIMIT 200"):
    lines = [l for l in (ana or '').split('\n') if l.strip()]
    mk = [i for i, l in enumerate(lines) if re.search(MARK, l)]
    if len(mk) == len(lines) - mk[0]:     # 标签之后没有正文
        nn += 1
        if len(samples) < 4:
            samples.append((qid, lines[mk[0]][:50]))
print('抽样 200 题中「标签块在尾部、后面无正文」%d 题' % nn)
for s in samples:
    print('  #%d %s' % s)
c.close()
