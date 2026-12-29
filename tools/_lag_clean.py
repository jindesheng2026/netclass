# -*- coding: utf-8 -*-
"""可捞回 1395 题的细节质检"""
import sqlite3, json, re, sys, os
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
NON = "('语文','英语','道法','生物','历史','地理','科学','')"
COND = pick_rules.cond('q', 'r.subject')
base = """coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>'' and coalesce(trim(r.dup_of),'')=''
  and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
  and coalesce(trim(r.stage),'') in ('小学','初中')
  and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)""" % NON
W = "from _lag_bak q join resources r on r.id=q.resource_id where " + base + " and (" + COND + ")"

RE_OPT = re.compile(r'^\s*(?:A\s*[.．、]|[A-D]\s*[.．、]\s*\S)')
RE_ANA = re.compile(r'(考点[:：]|故选|【解析】|解析[:：])')
RE_JUNK = re.compile(r'(M:\s|W:\s|听|朗读|Text\s*\d|听力)')

rows = con.execute("select q.id, r.subject, q.stem, q.options, q.answer, q.images, q.analysis " + W).fetchall()
good = []
for r in rows:
    st = (r['stem'] or '').strip(); ans = (r['answer'] or '').strip()
    if RE_OPT.match(st) or RE_ANA.search(st[:80]) or len(st) < 8 or not ans: continue
    try: o = json.loads(r['options'] or '[]')
    except: o = []
    good.append((r, o))

print("题干正常且有答案：%d 题" % len(good))

def longopt(o): return any(len(str(x)) > 40 for x in o)
def optcount_bad(o, qt=None): return len(o) not in (3,4,5)

clean = []; dirty = []
for r, o in good:
    bad = False
    if longopt(o): bad = True
    if len(o) not in (3,4,5): bad = True
    if RE_JUNK.search(r['stem'] or '') and len(r['stem']) < 40: bad = True
    (dirty if bad else clean).append((r, o))

print("  其中选项干净、无听力文本混入：%d" % len(clean))
print("  选项超长/选项数异常/混对话文本：%d" % len(dirty))

MEDIA = r"E:\jin\netclass\data\media"
withimg = sum(1 for r, o in clean if r['images'] and r['images'] != '[]')
miss = 0
for r, o in clean:
    if r['images'] and r['images'] != '[]':
        try: fns = json.loads(r['images'])
        except: fns = []
        if any(not os.path.exists(os.path.join(MEDIA, str(r['resource_id'] if 'resource_id' in r.keys() else ''), f)) for f in fns):
            miss += 1
print("  干净集中带图 %d 题" % withimg)

print("\n--- 干净集按学科")
from collections import Counter
c = Counter(r['subject'] for r, o in clean)
for k, v in c.most_common(): print("   %-6s %5d" % (k, v))

print("\n--- 干净集按题型")
c2 = Counter(con.execute("select qtype from _lag_bak where id=?", (r['id'],)).fetchone()[0] for r, o in clean)
for k, v in c2.most_common(): print("   %-8s %5d" % (k, v))

print("\n--- 干净集按卷数")
print("   %d 卷" % len(set(r['id'] for r, o in clean)))

print("\n--- 干净集抽样 8 道")
import random
for r, o in random.sample(clean, min(8, len(clean))):
    st = re.sub(r'\s+', ' ', re.sub(r'【[^】]{0,30}】', '', r['stem'] or ''))
    print("\n#%s [%s]" % (r['id'], r['subject']))
    print("   ", st[:120])
    print("   ", ' | '.join(str(x)[:25] for x in o[:4]))
    print("    答案:", (r['answer'] or '')[:30])
con.close()
