# -*- coding: utf-8 -*-
"""回填正确率自动核对：从原卷独立答案段解析「题号→选项字母」，与库内答案逐题比对"""
import sqlite3, sys, os, re, csv, random
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

E = r"data\export"
sc = {int(r["rid"]): r for r in csv.DictReader(open(os.path.join(E, "答案漏抓_扫描.csv"), encoding="utf-8-sig"))}
mf = [r for r in csv.DictReader(open(os.path.join(E, "答案回填_明细.csv"), encoding="utf-8-sig"))
      if int(r["filled"] or 0) >= 5 and sc.get(int(r["rid"]), {}).get("verdict") == "strong"]
random.seed(7)
random.shuffle(mf)

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
HEAD = re.compile(r'^\s*(参考答案|答案与解析|参考答案与解析|答案及解析|答案)')
LINE = re.compile(r'^\s*[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,4})\s*$')

same = diff = miss = checked = 0
bad = []
for r in mf[:60]:
    rid = int(r["rid"])
    res = c.execute("SELECT name,path FROM resources WHERE id=?", (rid,)).fetchone()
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
    for ln in lines[st:st + 400]:
        m = LINE.match(ln)
        if m:
            n = int(m.group(1))
            if n not in key:
                key[n] = m.group(2)
        if len(key) >= 20:
            break
    if len(key) < 5:
        continue
    rows = c.execute("SELECT seq,answer,has_answer,qtype FROM questions WHERE resource_id=? AND qtype='choice' ORDER BY seq", (rid,)).fetchall()
    got = 0
    for q in rows:
        seq = q["seq"]
        if seq not in key:
            continue
        checked += 1
        got += 1
        if not q["has_answer"]:
            miss += 1
            continue
        a = (q["answer"] or "").strip().upper()
        if a == key[seq].upper():
            same += 1
        else:
            diff += 1
            if len(bad) < 6:
                bad.append((rid, seq, key[seq], a, res["name"][:30]))
    if got == 0:
        checked -= 0
print("抽 %d 卷（strong 且有补回）" % min(60, len(mf)))
print("可对照选择题: %d  一致 %d  不一致 %d  库里仍无答案 %d" % (checked, same, diff, miss))
if checked:
    print("一致率: %.1f%%（不一致 %.1f%%）" % (100.0 * same / checked, 100.0 * diff / checked))
for b in bad:
    print("  差异 卷%d 第%d题 原文=%s 库内=%s %s" % b)
