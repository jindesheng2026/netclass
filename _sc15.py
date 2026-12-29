# -*- coding: utf-8 -*-
"""扫「解析尾部吞下一节板块标题」"""
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db

KW = [u'知识点 0', u'知识点0', u'能力提升练', u'【即学即练】', u'题型一', u'题型二', u'题型三',
      u'考点一', u'考点二', u'基础巩固练', u'综合拓展练', u'★考点']
END = [u'故答案为', u'故选', u'故答案为：', u'答：', u'答案为']

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("select id,resource_id,analysis from questions where pickable=1 and analysis != '' and length(analysis)>60").fetchall()
    print('扫描解析非空 >60 字：%d 题' % len(rows))
    hit = []
    for qid, rid, anl in rows:
        L = len(anl)
        for kw in KW:
            p = anl.find(kw)
            if p < 0:
                continue
            # 关键词须在中后段，且前面已出现收尾语
            if p < L * 0.45:
                continue
            head = anl[:p]
            if not any(e in head for e in END):
                continue
            hit.append((qid, rid, kw, p, L, anl[max(0, p - 60):p + 60]))
            break
    print('命中 %d 题' % len(hit))
    for h in hit[:14]:
        print('\n #%d [%s] pos=%d/%d' % (h[0], h[2], h[3], h[4]))
        print('  …%s…' % h[5].replace('\n', ' ⏎ '))
