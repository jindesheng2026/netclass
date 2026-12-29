# -*- coding: utf-8 -*-
"""全量核对：strong 卷（有独立答案段）里「题号→答案」与库内答案逐题比对
输出 data\export\答案回填_核对明细.csv
"""
import sqlite3, sys, os, re, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

E = r"data\export"
sc = {int(r["rid"]): r for r in csv.DictReader(open(os.path.join(E, "答案漏抓_扫描.csv"), encoding="utf-8-sig"))}
pool = sorted(k for k, v in sc.items() if v["verdict"] == "strong")
c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row

HEAD = re.compile(r'^\s*(参考答案|答案与解析|参考答案与解析|答案及解析|答案):?\s*$')
PAIR = re.compile(r'[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,4})(?![A-Za-z])')
TABLE_HEAD = re.compile(r'^\s*题号\s*[：:]?\s*((?:\d{1,3}\s*)+)$')
TABLE_ANS = re.compile(r'^\s*答案\s*[：:]?\s*((?:[A-E]{1,4}\s*)+)$')
ONLY = re.compile(r'^\s*[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,4})\s*$')

out = open(os.path.join(E, "答案回填_核对明细.csv"), "w", encoding="utf-8-sig", newline="")
w = csv.writer(out)
w.writerow(["rid", "subject", "seq", "src", "db", "verdict", "name"])

tot_same = tot_diff = tot_miss = 0
badq = []
for n, rid in enumerate(pool, 1):
    res = c.execute("SELECT name,path,subject FROM resources WHERE id=?", (rid,)).fetchone()
    try:
        lines, _ = extract_text_lines(res["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception:
        continue
    st = None
    for i, ln in enumerate(lines):
        if HEAD.match(ln) and i > len(lines) * 0.3:
            st = i
            break
    if st is None:
        continue
    key = {}
    seg = lines[st:st + 600]
    for j, ln in enumerate(seg):
        t = ln.strip()
        if not t:
            continue
        m = TABLE_HEAD.match(t)
        if m:
            nums = [int(x) for x in m.group(1).split()]
            # 下一条「答案 A C D」行
            for k in range(j + 1, min(j + 3, len(seg))):
                ma = TABLE_ANS.match(seg[k].strip())
                if ma:
                    vals = ma.group(1).split()
                    if len(vals) == len(nums):
                        for a, b in zip(nums, vals):
                            key.setdefault(a, b)
                    break
            continue
        for m in PAIR.finditer(t):
            key.setdefault(int(m.group(1)), m.group(2))
    if len(key) < 5:
        continue
    rows = c.execute("SELECT seq,answer,has_answer,qtype FROM questions WHERE resource_id=? AND qtype IN ('choice','multi','judge') ORDER BY seq", (rid,)).fetchall()
    for q in rows:
        seq = q["seq"]
        if seq not in key:
            continue
        src = key[seq].upper()
        if not q["has_answer"]:
            tot_miss += 1
            w.writerow([rid, res["subject"], seq, src, "", "未补", res["name"][:40]])
            continue
        db = (q["answer"] or "").strip().upper()
        if db == src:
            tot_same += 1
            w.writerow([rid, res["subject"], seq, src, db, "一致", res["name"][:40]])
        else:
            tot_diff += 1
            w.writerow([rid, res["subject"], seq, src, db, "不一致", res["name"][:40]])
            if len(badq) < 12:
                badq.append((rid, seq, src, db, res["name"][:26]))
    if n % 100 == 0:
        out.flush()
        print("  %d/%d  一致%d 不一致%d 未补%d" % (n, len(pool), tot_same, tot_diff, tot_miss), flush=True)
out.close()
print("完成：一致 %d / 不一致 %d / 未补 %d" % (tot_same, tot_diff, tot_miss))
if tot_same + tot_diff:
    print("一致率 %.1f%%" % (100.0 * tot_same / (tot_same + tot_diff)))
for b in badq:
    print("  差异 卷%d 第%d题 原文=%s 库内=%s %s" % b)
