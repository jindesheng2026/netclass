# -*- coding: utf-8 -*-
"""欠切扫描：题数 1-5（parsed/noanswer）的卷，抽正文数题号，判断是否「解析欠切」。
输出 data\export\欠切_扫描.csv
"""
import sqlite3, sys, os, re, csv, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rows = c.execute("""
  SELECT id,name,path,subject,question_count,answer_count,parse_status FROM resources
  WHERE parse_status IN ('parsed','noanswer') AND question_count BETWEEN 1 AND 5
  ORDER BY id""").fetchall()
print("候选:", len(rows), flush=True)

TOP = re.compile(r'^\s*(\d{1,3})\s*[.．、]\s*(.*)$')
SEC = re.compile(r'^\s*[一二三四五六七八九十]{1,3}\s*[、.．]')

out = open(r"data\export\欠切_扫描.csv", "w", encoding="utf-8-sig", newline="")
w = csv.writer(out)
w.writerow(["rid", "name", "subject", "q", "a", "status", "nums", "maxnum", "stemlines", "est_gain", "verdict"])

t0 = time.time()
cnt = {"undercut": 0, "ok": 0, "readfail": 0}
for i, r in enumerate(rows, 1):
    if i % 500 == 0:
        print("  %d/%d  %.0fs  %s" % (i, len(rows), time.time() - t0, cnt), flush=True)
    try:
        lines, _ = extract_text_lines(r["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception:
        cnt["readfail"] += 1
        w.writerow([r["id"], r["name"][:60], r["subject"], r["question_count"], r["answer_count"],
                    r["parse_status"], 0, 0, 0, 0, "readfail"])
        continue
    nums, maxnum, stem = 0, 0, 0
    for ln in lines:
        s = (ln or "").strip()
        if not s:
            continue
        m = TOP.match(s)
        if m:
            n = int(m.group(1))
            body = m.group(2).strip()
            if n <= 200 and (body or n > 0):
                nums += 1
                if n > maxnum:
                    maxnum = n
                if len(body) >= 12:
                    stem += 1
    est = max(maxnum, nums if nums > maxnum else maxnum)
    gain = max(0, est - r["question_count"])
    # 判定：正文有 ≥8 个题号、最大题号远大于库内题数、且有象样题干
    if maxnum >= 8 and maxnum >= 2 * r["question_count"] and stem >= 5:
        v = "undercut"
        cnt["undercut"] += 1
    else:
        v = "ok"
        cnt["ok"] += 1
    w.writerow([r["id"], r["name"][:60], r["subject"], r["question_count"], r["answer_count"],
                r["parse_status"], nums, maxnum, stem, gain, v])
out.close()
print("完成", cnt, "耗时 %.0fs" % (time.time() - t0))
