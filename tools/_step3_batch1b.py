# -*- coding: utf-8 -*-
"""第3步 第1批（收严后干跑）"""
import sqlite3, re, random, collections
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.qtype, q.analysis from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(trim(q.answer),'')='' and coalesce(trim(q.analysis),'')<>''""").fetchall()
BAD = re.compile(r'本题|考点|分析|故选|点评|思路|解题|【|】|\?\?|详见|以上|如下'
                 r'|解：|如图|连接|截取|∵|∴|证明|可知|不妨|设[^，。]{0,6}为')
def clean(v):
    v = re.sub(r'\s+', ' ', v.strip().strip('：:．.。;；,，'))
    return v
def ok(v):
    if not v or len(v) > 40: return False
    if BAD.search(v): return False
    if v.count('（') != v.count('）') or v.count('(') != v.count(')'): return False
    if v in ('略','无','同上'): return False
    return True
PAT = [
    (re.compile(r'【答案】\s*[:：]?\s*([^\n]{1,40})'), 'A'),
    (re.compile(r'故答案为\s*[:：]?\s*([^\n；;。]{1,40})'), 'B'),
    (re.compile(r'(?<!故)答案为\s*[:：]?\s*([^\n；;。]{1,40})'), 'C'),
]
hit = []
for r in rows:
    for rx, tag in PAT:
        m = rx.search(r['analysis'] or '')
        if not m: continue
        v = clean(m.group(1))
        if ok(v): hit.append((r['id'], r['qtype'], tag, v))
        break
print("通过校验：", len(hit))
random.seed(11)
print("\n--- 随机 30 条")
for x in random.sample(hit, 30):
    print("  #%-8s %-6s [%s] %s" % (x[0], x[1], x[2], x[3]))
con.close()
