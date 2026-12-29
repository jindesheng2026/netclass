# -*- coding: utf-8 -*-
"""只看「仅卡图数一条」的题：D200 放闸到 100 之后还剩哪些，各是什么形态"""
import sys, os, sqlite3, re, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import pick_rules

con = sqlite3.connect(r"data\app.db", timeout=120)
con.row_factory = sqlite3.Row

full = pick_rules.cond('q', 'r.subject')
# 把图数条整段替换成 1=1，其余条件一字不动（不能按 ' AND ' 切，条件内部就有 AND）
noimg, k = re.subn(r"\(length\(q\.stem\) - length\(replace\(q\.stem,'【IMG:'.*?<= 100", "1=1", full, flags=re.S)
assert k == 1, '图数条没剥干净 k=%r' % k
assert '【FIG:' not in noimg, '图数条没剥干净'

rows = con.execute("""SELECT q.id, q.resource_id, q.qtype, q.stem, q.answer, r.subject, r.grade, r.stage, r.name
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                  WHERE q.pickable=0 AND (""" + noimg + """)
                    AND COALESCE(r.internal_only,0)=0 AND COALESCE(r.category,'')<>'教辅'
                    AND COALESCE(trim(r.dup_of),'')=''""").fetchall()
print("「只卡图数一条」的题:", len(rows))

IMG = re.compile(r'【IMG:')
info = []
for r in rows:
    n = len(IMG.findall(r['stem'] or ''))
    info.append((n, r))
info.sort(key=lambda x: -x[0])
figs = [t[0] for t in info]
print("图数分布:", 'min %d / 中位 %d / max %d' % (min(figs), figs[len(figs)//2], max(figs)))
from collections import Counter
print("学科:", Counter(r['subject'] for _, r in info).most_common())
print("题型:", Counter(r['qtype'] for _, r in info).most_common())
print("有答案:", Counter(1 if (r['answer'] or '').strip() else 0 for _, r in info).most_common())
print("风格图 emf:", sum(1 for _, r in info if '.emf' in (r['stem'] or '')))
print("题干 100–300 字:", sum(1 for _, r in info if len(r['stem'] or '') < 300))
print()
for n, r in info[:8]:
    st = (r['stem'] or '').replace('\n', ' ')
    print('[%d 图] #%d 卷%d %s %s %s 题干 %d 字' % (n, r['id'], r['resource_id'], r['subject'], r['grade'], r['qtype'], len(st)))
    print('   卷:', (r['name'] or '')[:56])
    print('   头:', st[:90])
    print('   尾:', st[-90:])
