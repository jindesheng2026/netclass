# -*- coding: utf-8 -*-
"""第3步 批2/批3 干跑：答：型 / 原式＝型"""
import sqlite3, re, random
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.qtype, q.analysis from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(trim(q.answer),'')='' and coalesce(trim(q.analysis),'')<>''""").fetchall()
BAD = re.compile(r'本题|考点|分析|故选|点评|思路|解题|【|】|\?\?|详见|以上|如下'
                 r'|如图|连接|截取|∵|∴|证明|可知|不妨')
def clean(v):
    return re.sub(r'\s+', ' ', v.strip().strip('：:．.。;；,，'))
def ok(v, maxlen=40):
    if not v or len(v) > maxlen: return False
    if BAD.search(v): return False
    if v.count('（') != v.count('）') or v.count('(') != v.count(')'): return False
    if v in ('略','无','同上'): return False
    return True

# 批2：最后一个「答：」之后
h2 = []
for r in rows:
    t = r['analysis'] or ''
    i = t.rfind('答：')
    if i < 0: i = t.rfind('答:')
    if i < 0: continue
    seg = t[i+2:i+60]
    seg = re.split(r'[\n；;。]', seg)[0]
    v = clean(seg)
    if ok(v): h2.append((r['id'], r['qtype'], v))
print("批2 答：型 可提取", len(h2))

# 批3：原式＝，取最后一次
h3 = []
for r in rows:
    t = r['analysis'] or ''
    for pat in ('原式＝', '原式='):
        i = t.rfind(pat)
        if i < 0: continue
        seg = t[i+len(pat):i+len(pat)+50]
        seg = re.split(r'[\n；;。]', seg)[0]
        v = clean(seg)
        if ok(v, 50) and '＝' not in v and '=' not in v:
            h3.append((r['id'], r['qtype'], v))
        break
print("批3 原式=型 可提取", len(h3))
random.seed(3)
print("\n--- 批2 抽样 20")
for x in random.sample(h2, min(20, len(h2))):
    print("  #%-8s %-6s %s" % x)
print("\n--- 批3 抽样 15")
for x in random.sample(h3, min(15, len(h3))):
    print("  #%-8s %-6s %s" % x)
con.close()
