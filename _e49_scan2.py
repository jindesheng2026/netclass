# -*- coding: utf-8 -*-
"""D436 精确形态扫描（只读）
G1 公式洞：题干汉字间断口 >=2 且整段无数字/字母（公式层整段没抽出来）
G2 下标炸行：字母后紧跟 1 2（y 1 2 / x 1 2），排除表格数字串
G3 易错点条目冒充题干：短句、无填空线、无括号、无问号，含点评动词
G4 答案抽成公式字母碎片：answer 仅字母/分隔符，长度<=4
"""
import collections
import json
import os
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

HOLE = re.compile(r'[\u4e00-\u9fff]\s{1,4}[\u4e00-\u9fff]')
MATHCH = re.compile(r'[0-9A-Za-z]')
OPS = re.compile(r'[=+\-^/×÷]')
SUB12 = re.compile(r'[a-zA-Z]\s{1,3}1\s{1,3}2(?![0-9])')
CRITW = re.compile(r'直接|必须|否则|导致|错解|漏解|舍去|默认|务必|切忌|杜绝|切记|不要|一律|绝不')


def nz(s):
    return re.sub(r'\s+', '', s or '')


def main():
    con = sqlite3.connect(DB)
    con.execute('PRAGMA busy_timeout=900000')
    rows = con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,pickable FROM questions WHERE pickable=1").fetchall()
    g1 = g2 = g3 = g4 = 0
    byres = collections.defaultdict(lambda: [0, 0, 0, 0])
    samp = {k: [] for k in ('G1', 'G2', 'G3', 'G4')}
    ids = {k: [] for k in ('G1', 'G2', 'G3', 'G4')}
    for id_, rid, qt, st, an, ana, pk in rows:
        s = st or ''
        flat = nz(s)
        f1 = f2 = f3 = f4 = False
        if len(HOLE.findall(s)) >= 2 and not MATHCH.search(flat) and len(flat) >= 6:
            f1 = True
        if SUB12.search(s):
            f2 = True
        if (len(flat) < 80 and '_' not in s and '＿' not in s and '（' not in flat[-3:]
                and '?' not in flat and '？' not in flat and CRITW.search(flat)
                and not re.search(r'[0-9]', flat) and qt in ('solve', 'fill')):
            f3 = True
        a = nz(an)
        if 0 < len(a) <= 4 and a.isalpha() and re.search(r'[a-zA-Z]', a) and a not in ('A', 'B', 'C', 'D', 'AB', 'ABC', 'AC', 'AD', 'BC', 'BD', 'CD'):
            f4 = True
        for k, f in (('G1', f1), ('G2', f2), ('G3', f3), ('G4', f4)):
            if f:
                ids[k].append(id_)
                byres[rid][('G1', 'G2', 'G3', 'G4').index(k)] += 1
                if len(samp[k]) < 8:
                    samp[k].append((id_, rid, qt, flat[:70], a[:10]))
        g1 += f1
        g2 += f2
        g3 += f3
        g4 += f4
    print('在池 %d' % len(rows))
    for k, v in (('G1 公式洞', g1), ('G2 下标炸行', g2), ('G3 易错点条目', g3), ('G4 答案碎片', g4)):
        print('%s: %d' % (k, v))
    print('\n--- 各形态样例')
    for k in ('G1', 'G2', 'G3', 'G4'):
        print('[%s]' % k)
        for x in samp[k]:
            print('   #%-8s rid=%-7s %-5s | %s | ans=%s' % x)
    top = sorted(byres.items(), key=lambda kv: -sum(kv[1]))[:20]
    print('\n--- 命中最多的卷')
    for rid, c in top:
        nm = con.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
        tot = con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
        print('   rid=%-7s G1=%d G2=%d G3=%d G4=%d /卷内%d | %s' % (rid, c[0], c[1], c[2], c[3], tot, (nm[0] if nm else '')[:50]))
    json.dump({'counts': {'G1': g1, 'G2': g2, 'G3': g3, 'G4': g4}, 'ids': ids,
               'samp': samp, 'byres': {str(k): v for k, v in byres.items()}},
              open(os.path.join(EXP, '_d436_scan2.json'), 'w', encoding='utf-8'), ensure_ascii=False)


main()
