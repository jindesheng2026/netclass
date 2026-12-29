# -*- coding: utf-8 -*-
"""精确分类：
 A 结构：题干中嵌有「解:」(即答案被并进题干) 且其后还有「第N天/第N讲」标题  -> 三段切
 B 结构：只含「第N天/第N讲」标题、无内嵌答案 -> 标脏不切
 C 结构：标题只是题干里的普通文字（如「第100天时…」）-> 不动
"""
import os, sys, re, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

TIT = re.compile(r'(?:^|\n)\s*(第\s*\d+\s*[天讲][^\n]{0,25})')
ANS = re.compile(r'(?:^|\n|。|；|;|:\s*)\s*解[:：]')

rows = cur.execute("""SELECT id, resource_id, seq, stem FROM questions
    WHERE stem LIKE '%第%天%' OR stem LIKE '%第%讲%'""").fetchall()
A, B, C = [], [], []
for qid, rid, seq, s in rows:
    ms = list(TIT.finditer(s))
    am = ANS.search(s)
    if am and ms and ms[0].start() > am.start() + 20:
        A.append((qid, rid, seq, len(s), am.start(), ms[0].start(), ms[0].group(1).strip()[:22],
                  len(ms)))
    elif ms and ms[0].start() >= 200:
        B.append((qid, rid, seq, len(s), ms[0].start(), len(ms)))
    else:
        C.append((qid, rid, seq, len(s)))

print('A 题干含答案+后续标题（可三段切）:', len(A))
for x in sorted(A, key=lambda y: -y[3])[:16]:
    print('   id=%-8d 卷=%-6d seq=%-3d 长=%-6d 解在%-5d 标题在%-6d %-22s 标题数=%d' % x)
print('\nB 纯汇编块（只标脏）:', len(B))
for x in sorted(B, key=lambda y: -y[3])[:8]:
    print('   id=%-8d 卷=%-6d seq=%-3d 长=%-6d 标题在%d 标题数=%d' % x)
print('\nC 标题只是正文文字（不动）:', len(C))
con.close()
