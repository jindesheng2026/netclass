# -*- coding: utf-8 -*-
"""[2] 答案卷内容判定（dry）：题数<=5 且名字像答案文件的卷，按正文判是不是「纯答案解析文件」。
输出 data\export\答案卷_判定.csv
"""
import sqlite3, sys, os, re, csv, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row

PAIR_INLINE = re.compile(r'[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,6})(?![A-Za-z0-9])')
NUM_LINE = re.compile(r'^\s*[（(]?\s*(\d{1,3})\s*[.．、]')
ANS_HEAD = re.compile(r'^\s*(参考答案|答案与解析|参考答案与解析|答案及解析|答案|【答案】)\s*[：:]?\s*$')
STEM_HINT = re.compile(r'（\s*）|\(\s*\)|下列|如图|计算|求|解答|分析|判断|选择|填空|简答|材料')


rows = c.execute("""
  SELECT id,name,path,subject,question_count,answer_count,parse_status FROM resources
  WHERE (name LIKE '%答案%' OR name LIKE '%解析版%' OR name LIKE '%全解%')
    AND parse_status IN ('parsed','noanswer') AND question_count<=5
""").fetchall()
print("候选:", len(rows))

out = open(r"data\export\答案卷_判定.csv", "w", encoding="utf-8-sig", newline="")
w = csv.writer(out)
w.writerow(["rid", "name", "subject", "q", "a", "numlines", "stemlines", "anspairs",
            "anshead", "verdict"])
cnt = {"answerfile": 0, "paper": 0, "unclear": 0}
for r in rows:
    try:
        lines, _ = extract_text_lines(r["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception:
        cnt["unclear"] += 1
        w.writerow([r["id"], r["name"][:60], r["subject"], r["question_count"], r["answer_count"],
                    0, 0, 0, 0, "readfail"])
        continue
    nums = st = pairs = 0
    head = 0
    for i, ln in enumerate(lines):
        s = (ln or "").strip()
        if not s:
            continue
        if ANS_HEAD.match(s):
            head += 1
        m = NUM_LINE.match(s)
        if m:
            nums += 1
            nxt = (lines[i + 1] or "").strip() if i + 1 < len(lines) else ""
            body = s[m.end():].strip()
            # 题号行本身带长题干 或 下一行是长题干 -> 算题干行
            if len(body) >= 22 and not re.fullmatch(r'[A-Ea-e]{1,6}[。.]?', body):
                st += 1
            elif len(nxt) >= 22 and not re.match(r'^\s*[A-Ea-e]{1,6}\s*[。.]?\s*$', nxt) and not ANS_HEAD.match(nxt):
                st += 1
        for mm in PAIR_INLINE.finditer(s):
            if len(mm.group(2)) <= 4:
                pairs += 1
    # 判定
    if nums == 0:
        v = "unclear"
    elif st == 0 and (pairs >= 5 or (head >= 1 and nums >= 5)):
        v = "answerfile"
    elif st <= max(2, nums * 0.25) and pairs >= max(5, nums * 0.6):
        v = "answerfile"
    elif st >= 3:
        v = "paper"
    else:
        v = "unclear"
    cnt[v] += 1
    w.writerow([r["id"], r["name"][:60], r["subject"], r["question_count"], r["answer_count"],
                nums, st, pairs, head, v])
out.close()
print(cnt)
