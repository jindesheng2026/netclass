# -*- coding: utf-8 -*-
r"""stage3_pick_ans.py —— 从解析「故选X」补 answer
用法: python tools\stage3_pick_ans.py [--apply]
"""
import sqlite3, re, sys, json, collections, csv

DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
OUT = r'E:\jin\netclass\data\export\故选补答案_20261205.csv'

# 「故选B」「故选：D」「故选 A、B、C」「故选AC」都能抓全
RE_PICK = re.compile(r'故\s*选\s*[:：]?\s*((?:[A-H]\s*[、,，和及]?\s*){1,4})(?![A-Za-z])')
RE_BAD = re.compile(r'(?:不正确|错误)的?是')   # 反向问法，先标记待核

c = sqlite3.connect(DB)
ok, bad, sample = [], [], []
for qid, rid, seq, qt, opts, ans, ana in c.execute(
        "select id, resource_id, seq, qtype, options, answer, analysis from questions "
        "where pickable=1 and qtype in ('choice','multi') "
        "and (answer is null or trim(answer)='') and length(coalesce(analysis,''))>20"):
    ms = RE_PICK.findall(ana or '')
    if not ms:
        continue
    try:
        nopt = len([x for x in json.loads(opts or '[]') if str(x).strip()])
    except Exception:
        continue
    raw = ms[-1]                      # 取最后一次「故选」，通常是结论
    letters = [x for x in re.findall(r'[A-H]', raw)]
    if not letters or len(set(letters)) != len(letters):
        continue
    got = ''.join(sorted(letters))
    if any(ord(x) - 65 >= nopt for x in letters):
        bad.append((qid, rid, seq, got, nopt, (ana or '')[-60:].replace('\n', ' ')))
        continue
    if len(letters) > 1 and qt != 'multi':
        bad.append((qid, rid, seq, got, nopt, '[多字母但非多选] ' + (ana or '')[-60:].replace('\n', ' ')))
        continue
    ok.append((qid, rid, seq, ''.join(letters), nopt, (ana or '')[-70:].replace('\n', ' ')))

print('可补 %d 题，拒 %d 题' % (len(ok), len(bad)))
print('\n=== 抽样 15 ===')
for r in ok[:15]:
    print('  #%d 卷%d seq%d -> %s (选项%d) | ...%s' % r)
print('\n=== 拒收 8 ===')
for r in bad[:8]:
    print('  #%d 卷%d seq%d -> %s (选项%d) | %s' % r)

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '补答案', '选项数', '解析尾'])
    w.writerows(ok)
print('\n清单:', OUT)

if APPLY:
    c.executemany("update questions set answer=?, has_answer=1 where id=? and (answer is null or trim(answer)='')",
                  [(r[3], r[0]) for r in ok])
    c.commit()
    n = c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0]
    print('已写入 %d 题，池内 has_answer=1 合计 %d' % (len(ok), n))
else:
    print('[dry run] 加 --apply 执行')
c.close()
