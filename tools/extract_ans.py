# -*- coding: utf-8 -*-
"""第3步：从解析里回填答案（分批）

批1  【答案】 / 故答案为 / 答案为 前缀式
用法：python tools/extract_ans.py 1 --run
"""
import sqlite3, re, sys, json, gzip, os, time, csv, collections

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export"
BK = r"E:\jin\netclass\data\backup"

BAD = re.compile(r'本题|考点|分析|故选|点评|思路|解题|【|】|\?\?|详见|以上|如下'
                 r'|解：|如图|连接|截取|∵|∴|证明|可知|不妨|设[^，。]{0,6}为')
PAT1 = [
    (re.compile(r'【答案】\s*[:：]?\s*([^\n]{1,40})'), 'A'),
    (re.compile(r'故答案为\s*[:：]?\s*([^\n；;。]{1,40})'), 'B'),
    (re.compile(r'(?<!故)答案为\s*[:：]?\s*([^\n；;。]{1,40})'), 'C'),
]

def clean(v):
    return re.sub(r'\s+', ' ', v.strip().strip('：:．.。;；,，'))

def ok(v):
    if not v or len(v) > 40: return False
    if BAD.search(v): return False
    if v.count('（') != v.count('）') or v.count('(') != v.count(')'): return False
    if v in ('略', '无', '同上'): return False
    return True

def main():
    stage = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1
    run = '--run' in sys.argv
    con = sqlite3.connect(DB, timeout=180); con.row_factory = sqlite3.Row
    rows = con.execute("""select q.id, q.qtype, q.analysis from questions q join resources r on r.id=q.resource_id
      where r.subject='数学' and coalesce(trim(q.answer),'')='' and coalesce(trim(q.analysis),'')<>''""").fetchall()
    hit = []
    for r in rows:
        for rx, tag in PAT1:
            m = rx.search(r['analysis'] or '')
            if not m: continue
            v = clean(m.group(1))
            if ok(v): hit.append((r['id'], r['qtype'], tag, v))
            break
    print("批%d 可回填 %d 题（候选 %d）" % (stage, len(hit), len(rows)))
    cnt = collections.Counter(x[1] for x in hit)
    print("按题型：", dict(cnt))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, '答案提取_第%d批_20261206.csv' % stage)
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['题号','题型','判据','提取答案']); w.writerows(hit)
    print("清单 ->", p)
    if not run:
        print("（干跑，未写库）"); con.close(); return
    ts = time.strftime('%Y%m%d_%H%M%S')
    bp = os.path.join(BK, '_ansfill_b%d_%s.jsonl.gz' % (stage, ts))
    with gzip.open(bp, 'wt', encoding='utf-8') as f:
        for qid, qt, tag, v in hit:
            f.write(json.dumps({'id': qid, 'qtype': qt, 'answer': v, 'tag': tag}, ensure_ascii=False) + "\n")
    print("备份 ->", bp, "%.2f MB" % (os.path.getsize(bp)/1048576.0))
    with con:
        con.executemany("UPDATE questions SET answer=?, has_answer=1 WHERE id=? AND coalesce(trim(answer),'')=''",
                        [(v, qid) for qid, qt, tag, v in hit])
    n = con.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
      where r.subject='数学' and coalesce(trim(q.answer),'')<>''""").fetchone()[0]
    print("写库完成。数学有答案：%d" % n)
    con.close()

if __name__ == '__main__':
    main()
