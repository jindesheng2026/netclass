# -*- coding: utf-8 -*-
"""第3步 批2：答：型回填（收紧后写库）"""
import sqlite3, re, random, json, gzip, os, time, csv
DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB, timeout=180); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.qtype, q.analysis from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(trim(q.answer),'')='' and coalesce(trim(q.analysis),'')<>''""").fetchall()
BAD = re.compile(r'本题|考点|分析|故选|点评|思路|解题|【|】|\?\?|详见|以上|如下'
                 r'|如图|连接|截取|∵|∴|证明|可知|不妨|因为|所以|则|即|得[到出]?|□|○|（）|\(\s*\)')
def clean(v):
    return re.sub(r'\s+', ' ', v.strip().strip('：:．.。;；,，'))
def ok(v):
    if not (5 <= len(v) <= 60): return False
    if BAD.search(v): return False
    if v.count('（') != v.count('）') or v.count('(') != v.count(')'): return False
    if v in ('略','无','同上'): return False
    return True
hit = []
for r in rows:
    t = r['analysis'] or ''
    i = max(t.rfind('答：'), t.rfind('答:'))
    if i < 0: continue
    seg = re.split(r'[\n；;。]', t[i+2:i+70])[0]
    v = clean(seg)
    if ok(v): hit.append((r['id'], r['qtype'], v))
print("批2 收紧后可回填", len(hit))
random.seed(5)
print("--- 抽样 10")
for x in random.sample(hit, 10):
    print("  #%-8s %-6s %s" % x)
p = r"E:\jin\netclass\data\export\答案提取_第2批_20261206.csv"
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['题号','题型','提取答案']); w.writerows(hit)
bp = r"E:\jin\netclass\data\backup\_ansfill_b2_%s.jsonl.gz" % time.strftime('%Y%m%d_%H%M%S')
with gzip.open(bp, 'wt', encoding='utf-8') as f:
    for qid, qt, v in hit:
        f.write(json.dumps({'id': qid, 'qtype': qt, 'answer': v}, ensure_ascii=False) + "\n")
print("备份", bp, "%.2f MB" % (os.path.getsize(bp)/1048576.0))
with con:
    con.executemany("UPDATE questions SET answer=?, has_answer=1 WHERE id=? AND coalesce(trim(answer),'')=''",
                    [(v, qid) for qid, qt, v in hit])
n = con.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' and coalesce(trim(q.answer),'')<>''""").fetchone()[0]
t = con.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
  where r.subject='数学'""").fetchone()[0]
print("写库完成。数学有答案 %d / %d (%.1f%%)" % (n, t, 100.0*n/t))
con.close()
