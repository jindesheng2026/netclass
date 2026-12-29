# -*- coding: utf-8 -*-
"""第3步 第1批（干跑）：从解析里抽「【答案】/故答案为」型答案，看准确率"""
import sqlite3, re, random, collections
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.qtype, q.analysis from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(trim(q.answer),'')='' and coalesce(trim(q.analysis),'')<>''""").fetchall()

BAD = re.compile(r'本题|考点|分析|故选|点评|思路|解题|【|】|\?\?|详见|略|以上|如下')
def clean(v):
    v = v.strip().strip('：:．.。;；,，')
    v = re.sub(r'\s+', ' ', v)
    return v
def ok(v):
    if not v or len(v) > 80: return False
    if BAD.search(v): return False
    if v.count('（') != v.count('）') or v.count('(') != v.count(')'): return False
    return True

PAT = [
    (re.compile(r'【答案】\s*[:：]?\s*([^\n]{1,80})'), 'A'),
    (re.compile(r'故答案为\s*[:：]?\s*([^\n；;。]{1,60})'), 'B'),
    (re.compile(r'(?<!故)答案为\s*[:：]?\s*([^\n；;。]{1,60})'), 'C'),
]
hit = []; stat = collections.Counter()
for r in rows:
    t = r['analysis'] or ''
    for rx, tag in PAT:
        m = rx.search(t)
        if not m: continue
        v = clean(m.group(1))
        stat[tag] += 1
        if ok(v):
            hit.append((r['id'], r['qtype'], tag, v[:60]))
        break
print("总可提取（原始命中）：", dict(stat))
print("通过校验：", len(hit))
print("\n--- 随机 25 条抽样")
random.seed(7)
for x in random.sample(hit, 25):
    print("  #%-8s %-6s [%s] %s" % (x[0], x[1], x[2], x[3]))
con.close()
