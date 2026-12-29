# -*- coding: utf-8 -*-
r"""stage5_misc.py —— 选项重复 / 题干过短 / 答案超出选项数 单题剔除
用法: python tools\stage5_misc.py [--apply]
"""
import sqlite3, re, json, sys, csv

DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
OUT = r'E:\jin\netclass\data\export\零星剔除_20261205.csv'
RE_LETTER = re.compile(r'^[A-H]$')

c = sqlite3.connect(DB)
BLOCKED = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}
kill = []
for qid, rid, seq, qt, stem, opts, ans in c.execute(
        "select id, resource_id, seq, qtype, stem, options, answer from questions where pickable=1"):
    if rid in BLOCKED:
        continue
    stem = stem or ''; ans = (ans or '').strip()
    try:
        ne = [str(x) for x in json.loads(opts or '[]') if str(x).strip()]
    except Exception:
        ne = []
    why = None
    if qt in ('choice', 'multi') and len(ne) >= 2:
        s = [re.sub(r'\s+', ' ', x).strip() for x in ne]   # 折叠空格，不删除（Maybe≠May be）
        if len(set(s)) < len(s):
            why = '选项重复'
    if not why and len(re.sub(r'\s+', '', stem)) < 6:
        why = '题干过短'
    if not why and qt in ('choice', 'multi') and ne and RE_LETTER.match(ans):
        if ord(ans) - 65 >= len(ne):
            why = '答案超出选项数'
    if why:
        kill.append((qid, rid, seq, why, (stem or '')[:60].replace('\n', ' '), ' ; '.join(x[:18] for x in ne[:5])))

print('剔除 %d 题：%s' % (len(kill), __import__('collections').Counter(r[3] for r in kill).most_common()))
for r in kill[:12]:
    print('  #%d 卷%d seq%d [%s] %s' % r[:5])
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '原因', '题干头', '选项'])
    w.writerows(kill)
print('清单:', OUT)
if APPLY:
    c.executemany("update questions set pickable=0 where id=?", [(r[0],) for r in kill])
    c.commit()
    print('已剔除，池内剩余 %d 题' % c.execute("select count(*) from questions where pickable=1").fetchone()[0])
else:
    print('[dry run] 加 --apply 执行')
c.close()
