# -*- coding: utf-8 -*-
"""全量扫描 ans=0 的卷：正文里到底有没有答案段（判断"答案段漏抓"）
判据：
  strong  —— 出现独立答案区标题（参考答案/答案与解析…，且不在前 12%）
  weak    —— 【答案】/答案：/故答案为 等标记 >= 5 处
  none    —— 都没有（真没答案，或答案全是图片）
输出 data\export\答案漏抓_扫描.csv（支持断点续跑：已有 rid 跳过）
"""
import sqlite3, sys, os, re, time, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

DB = r"data\app.db"
OUT = r"data\export\答案漏抓_扫描.csv"

ANS_HEAD = re.compile(r'^\s*(?:参考答案|答案与解析|参考答案与解析|答案及解析|参考答案及评分标准|参考答案与试题解析|答案)')
MARK = re.compile(r'【(?:答案|详解|分析|解答|点睛|点评)】|答案\s*[：:]|故答案为')

c = sqlite3.connect(DB)
rows = c.execute("""SELECT id, path, name, subject, stage, grade, question_count, answer_count
   FROM resources WHERE parse_status IN ('parsed','noanswer') AND COALESCE(answer_count,0)=0
   ORDER BY id""").fetchall()

done = set()
if os.path.exists(OUT):
    with open(OUT, encoding="utf-8-sig") as f:
        for i, ln in enumerate(csv.reader(f)):
            if i and ln and ln[0].isdigit():
                done.add(int(ln[0]))
rows = [r for r in rows if r[0] not in done]
print("待扫", len(rows), "已扫", len(done), flush=True)

new = not os.path.exists(OUT)
t0 = time.time()
with open(OUT, "a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
    w = csv.writer(f)
    if new:
        w.writerow(["rid", "subject", "grade", "q", "a", "lines", "heads", "marks", "verdict", "name"])
    for n, (rid, path, name, subj, stage, grade, qc, ac) in enumerate(rows, 1):
        try:
            lines, _ = extract_text_lines(path, media_dir=None, prefix='r')
        except Exception as e:
            w.writerow([rid, subj, grade, qc, ac, -1, -1, -1, "ERR:" + repr(e)[:60], name])
            continue
        heads = sum(1 for i, x in enumerate(lines) if ANS_HEAD.match(x) and i > len(lines) * 0.12)
        marks = sum(1 for x in lines if MARK.search(x))
        if heads >= 1:
            verdict = "strong"
        elif marks >= 5:
            verdict = "weak"
        else:
            verdict = "none"
        w.writerow([rid, subj, grade, qc, ac, len(lines), heads, marks, verdict, name])
        if n % 500 == 0:
            f.flush()
            print("  %d/%d  %.0fs" % (n, len(rows), time.time() - t0), flush=True)
print("done %.0fs" % (time.time() - t0), flush=True)
