# -*- coding: utf-8 -*-
"""批4 干跑：∴ 结论型 + 回填效果抽查"""
import sqlite3, re, random
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.qtype, q.analysis from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(trim(q.answer),'')='' and coalesce(trim(q.analysis),'')<>''""").fetchall()
BAD = re.compile(r'本题|考点|分析|故选|点评|思路|解题|【|】|\?\?|详见|以上|如下'
                 r'|如图|连接|截取|∵|证明|可知|不妨|因为|所以|□|○|（）|\(\s*\)')
def clean(v): return re.sub(r'\s+', ' ', v.strip().strip('：:．.。;；,，'))
def ok(v, mx=40):
    if not (1 <= len(v) <= mx): return False
    if BAD.search(v): return False
    if v.count('（') != v.count('）') or v.count('(') != v.count(')'): return False
    return v not in ('略','无','同上')
hit = []
for r in rows:
    t = r['analysis'] or ''
    i = t.rfind('∴')
    if i < 0: continue
    seg = re.split(r'[\n；;。]', t[i+1:i+60])[0]
    v = clean(seg)
    if ok(v) and '=' not in v and '＝' not in v or (ok(v) and re.match(r'^[A-Za-z]?\(?[\-\d\.,，]', v)):
        hit.append((r['id'], r['qtype'], v))
print("批4 ∴型 可提取", len(hit))
random.seed(7)
print("--- 抽样 15")
for x in random.sample(hit, min(15, len(hit))):
    print("  #%-8s %-6s %s" % x)
print("\n--- 回填效果抽查：随机 6 道已回填题")
for r in con.execute("""select id, qtype, substr(stem,1,70) s, answer, substr(analysis,1,90) a
  from questions where id in (1700439,1573156,736004,1037146,756949,1725551,1771190)"""):
    print("  #%s [%s]\n    题干: %s\n    答案: %s\n    解析: %s" % (r['id'], r['qtype'], r['s'], r['answer'], r['a']))
con.close()
