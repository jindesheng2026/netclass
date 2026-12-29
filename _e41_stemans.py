# -*- coding: utf-8 -*-
"""D435 题干里带答案：全库扫描（只读，不写库）
现象（#1735042）：填空题的原卷把答案跟题干写在同一行，解析时答案被当题干文本抽进 stem，
于是题干末尾就是答案，学生一看题就等于看到答案。

两种形态：
  P1 题干尾部就是 answer（归一后相同）
  P2 题干里出现「答案：/故答案为/故填/故答案是」这类答案引导句
"""
import json
import os
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

SP = re.compile(r"[\s\u3000]+")
PAR = str.maketrans({'（': '(', '）': ')', '，': ',', '。': '.', '：': ':', '−': '-', '－': '-',
                     '（': '(', '＝': '=', '√': '√'})
TAIL = re.compile(r"[\s。．.,，;；:：]+$")


def norm(s):
    s = (s or '')
    s = SP.sub('', s)
    s = s.translate(PAR)
    s = TAIL.sub('', s)
    return s


def main():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("""SELECT id,resource_id,qtype,stem,answer,analysis,has_answer,pickable
                          FROM questions
                          WHERE COALESCE(answer,'')<>'' AND COALESCE(stem,'')<>''""").fetchall()
    p1, p2 = [], []
    for id_, rid, qt, stem, ans, ana, ha, pk in rows:
        na = norm(ans)
        if len(na) >= 2:
            ns = norm(stem)
            if ns.endswith(na) and len(ns) > len(na):
                keep = len(ns) - len(na)
                p1.append({'id': id_, 'rid': rid, 'qtype': qt, 'pickable': pk, 'has_answer': ha,
                           'keep': keep, 'ans': ans[:60], 'stem': stem[:200]})
        m = re.search(r"(故答案为|故填|答案[:：]|故答案是|答案为)", stem or '')
        if m:
            p2.append({'id': id_, 'rid': rid, 'qtype': qt, 'pickable': pk,
                       'mark': m.group(1), 'stem': stem[:200]})
    print('全库带答案的题:', len(rows))
    print('P1 题干尾部=答案:', len(p1), '｜其中在池:', sum(1 for x in p1 if x['pickable'] == 1))
    print('   截断后还剩 <8 字:', sum(1 for x in p1 if x['keep'] < 8),
          '｜其中在池:', sum(1 for x in p1 if x['keep'] < 8 and x['pickable'] == 1))
    print('P2 题干含答案引导句:', len(p2), '｜其中在池:', sum(1 for x in p2 if x['pickable'] == 1))
    for x in p1[:15]:
        print('  P1', x['id'], x['qtype'], 'keep=%d' % x['keep'], '|', x['stem'][:90])
    for x in p2[:15]:
        print('  P2', x['id'], x['qtype'], x['mark'], '|', x['stem'][:90])
    json.dump({'p1': p1, 'p2': p2}, open(os.path.join(EXP, '_d435_scan.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


main()
