# -*- coding: utf-8 -*-
"""抽样看 A 类 / C 类的实际内容，确认判据是否可靠"""
import os, sys, re, sqlite3, random
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
random.seed(11)

HEAD = "(%s)" % " OR ".join(["stem LIKE '解:%'", "stem LIKE '解：%'", "stem LIKE '答案%'",
                            "stem LIKE '【答案】%'", "stem LIKE '答:%'", "stem LIKE '答：%'",
                            "stem LIKE '分析%'", "stem LIKE '解析:%'", "stem LIKE '解析：%'",
                            "stem LIKE '证明:%'", "stem LIKE '证明：%'", "stem LIKE '点评%'",
                            "stem LIKE '思路%'", "stem LIKE '【点睛】%'"])

def n_jie(t):
    return len(re.findall(r'(^|\n|。|;|；)\s*解[:：]', t))

rows = cur.execute("SELECT id, resource_id, seq, stem FROM questions WHERE " + HEAD).fetchall()
A = [(i, r, q, s) for i, r, q, s in rows if len(s or '') < 800 and n_jie(s or '') <= 1
     and len(re.findall(r'第\s*\d+\s*[天讲课时节]|【例\s*\d+】|专题\s*\d+', s or '')) <= 1]
C = [(i, r, q, s) for i, r, q, s in rows if not (len(s or '') < 800 and n_jie(s or '') <= 1
     and len(re.findall(r'第\s*\d+\s*[天讲课时节]|【例\s*\d+】|专题\s*\d+', s or '')) <= 1)
     and not (len(s or '') >= 1500 and (n_jie(s or '') >= 2 or len(re.findall(r'第\s*\d+\s*[天讲课时节]|【例\s*\d+】|专题\s*\d+', s or '')) >= 2))]

print('=== A 类随机 8 条 ===')
for i, r, q, s in random.sample(A, 8):
    print('\nid=%d 卷=%d seq=%d' % (i, r, q))
    print('  ', re.sub(r'【IMG:[^】]+】', '〔图〕', s[:230]).replace('\n', ' '))

print('\n=== C 类随机 5 条 ===')
for i, r, q, s in random.sample(C, 5):
    print('\nid=%d 卷=%d seq=%d 长=%d' % (i, r, q, len(s)))
    print('  ', re.sub(r'【IMG:[^】]+】', '〔图〕', s[:230]).replace('\n', ' '))
con.close()
