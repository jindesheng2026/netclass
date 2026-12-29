# -*- coding: utf-8 -*-
"""D436 解析错误的形态扫描（只读）：用户报 5 题 → 找共性 → 全库量
形态：
  A 公式洞：题干有填空线，但整段没有数字/字母/运算符（公式层没抽出来）
  B 下标炸行：x 1 2 / y 1 2 这种下标被拆成空格分隔的数字
  C 点评冒充题干：以「忽略 / 易错 / 注意」开头，讲的是解题易错点而不是题目
"""
import collections
import json
import os
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

HOLE = re.compile(r'[_＿]{3,}|＿+')
MATH = re.compile(r'[0-9A-Za-z=+\-*/^()（）]')
SUB = re.compile(r'[a-zA-Z]\s+[0-9１-９]\s+[0-9１-９]')
CRIT = re.compile(r'^(忽略|易错|注意|警惕|【易错|易错点)')


def main():
    con = sqlite3.connect(DB)
    con.execute('PRAGMA busy_timeout=900000')
    rows = con.execute("""SELECT id,resource_id,qtype,stem,answer,pickable
                          FROM questions WHERE pickable=1""").fetchall()
    A = B = C = 0
    byres = collections.Counter()
    samp = {'A': [], 'B': [], 'C': []}
    for id_, rid, qt, st, an, pk in rows:
        s = st or ''
        flat = re.sub(r'[\s\u3000]', '', s)
        if HOLE.search(s) and not MATH.search(flat):
            A += 1
            byres[rid] += 1
            if len(samp['A']) < 6:
                samp['A'].append((id_, rid, qt, s[:80]))
        if SUB.search(s):
            B += 1
            byres[rid] += 1
            if len(samp['B']) < 6:
                samp['B'].append((id_, rid, qt, s[:80]))
        if CRIT.search(flat[:6]) and len(flat) < 120 and '？' not in flat and '?' not in flat:
            C += 1
            byres[rid] += 1
            if len(samp['C']) < 6:
                samp['C'].append((id_, rid, qt, s[:80]))
    print('在池 %d' % len(rows))
    print('A 公式洞:', A)
    print('B 下标炸行:', B)
    print('C 点评冒充题干:', C)
    print('受影响的卷数:', len(byres), '｜卷内命中题数前 15:')
    for rid, n in byres.most_common(15):
        nm = con.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
        tot = con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
        print('   rid=%s 命中 %d / 卷内 %d | %s' % (rid, n, tot, (nm[0] if nm else '')[:56]))
    for k in ('A', 'B', 'C'):
        print('--- %s 样例' % k)
        for x in samp[k]:
            print('   #%s rid=%s %s | %s' % (x[0], x[1], x[2], x[3]))
    json.dump({'counts': {'A': A, 'B': B, 'C': C}, 'byres': dict(byres),
               'samp': samp}, open(os.path.join(EXP, '_d436_scan.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


main()
