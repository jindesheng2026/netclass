# -*- coding: utf-8 -*-
r"""ans_mark.py —— 「答案空但解析有」中，解析带明确答案标记的比例"""
import sqlite3, re, collections

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
RE_ANS = re.compile(r'(?:【答案】|答案[:：]|故答案|故填|故选)')
cnt = collections.Counter()
samples = collections.defaultdict(list)
for qid, rid, seq, qt, ans, ana in c.execute(
        "select id, resource_id, seq, qtype, answer, analysis from questions "
        "where pickable=1 and (answer is null or trim(answer)='') and length(coalesce(analysis,''))>20"):
    ana = ana or ''
    if '【答案】' in ana or '答案：' in ana or '答案:' in ana:
        k = '明确【答案】/答案：标记'
    elif '故填' in ana or '故答案为' in ana:
        k = '「故填/故答案为」'
    elif '故选' in ana:
        k = '「故选」'
    else:
        k = '无标记（只有解题过程）'
    cnt[k] += 1
    if len(samples[k]) < 3:
        samples[k].append((qid, rid, seq, qt, ana[:110].replace('\n', ' ')))

tot = sum(cnt.values())
print('总 %d 题' % tot)
for k, n in cnt.most_common():
    print('  %-22s %6d  (%.1f%%)' % (k, n, 100.0 * n / tot))
    for s in samples[k]:
        print('       #%d 卷%d seq%d %s | %s' % (s[0], s[1], s[2], s[3], s[4]))
c.close()
