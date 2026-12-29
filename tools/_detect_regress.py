# -*- coding: utf-8 -*-
"""D202 回归：detect_answer_start 加「含 ≥2 公式图 / ≥4 行超长题干就否决」后，
有没有把真正的卷末答案区也否掉。做法是同一份源码跑新旧两版，逐卷比对。"""
import os
import random
import re
import sys
import traceback

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db
import parser
import textkit

N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
SUBJ = sys.argv[2] if len(sys.argv) > 2 else ''

# 旧版：把新加的否决块从函数源码里删掉，再单独 exec 一份
src = open(os.path.join(ROOT, "parser.py"), encoding="utf-8").read()
i = src.index("def detect_answer_start")
j = src.index("\ndef ", i + 10)
fn = src[i:j]
a = fn.index("                # 否决（D202）")
b = fn.index("                return i", a)
fn_old = fn[:a] + fn[b:]
ns = dict(parser.__dict__)
exec(compile(fn_old, "<old_detect>", "exec"), ns)
old_fn = ns["detect_answer_start"]

rows = db.qall("""SELECT id,name,path,subject,parse_status,answer_count FROM resources
                  WHERE path IS NOT NULL AND path<>'' AND parse_status IN ('parsed','noanswer')
                    AND (?='' OR subject=?)
                  ORDER BY RANDOM() LIMIT ?""", (SUBJ, SUBJ, N * 3))
random.seed(20261207)
print("候选 %d 卷（学科=%s），目标 %d 卷" % (len(rows), SUBJ or "全部", N))

ok = skip = 0
diff = []
for r in rows:
    if ok >= N:
        break
    try:
        lines = textkit.extract_text_lines(r["path"])[0]
    except Exception:
        skip += 1
        continue
    if not lines or len(lines) < 20:
        skip += 1
        continue
    old = old_fn(lines)
    new = parser.detect_answer_start(lines)
    ok += 1
    if old != new:
        diff.append((r, old, new, lines))

print("实际比对 %d 卷（跳过 %d），识别结果不同 %d 卷" % (ok, skip, len(diff)))
print()
for r, old, new, lines in diff[:15]:
    print("卷%d [%s] %s" % (r["id"], r["subject"], r["name"][:40]))
    print("   旧=%s 新=%s（共 %d 行）" % (old, new, len(lines)))
    if old is not None:
        for ln in lines[old:old + 4]:
            print("     >", ln.strip()[:90])
    print()
mis = [x for x in diff
       if x[1] is not None and re.search(r"答案|解析|参考|详解|点评", "".join(x[3][x[1]:x[1] + 3]))]
print("被否掉的卷里，答案区前 3 行确实含「答案/解析/参考」字样的：%d 卷（疑似误伤）" % len(mis))
for r, old, new, lines in mis:
    print("   卷%d [%s] %s | 旧=%s 新=%s" % (r["id"], r["subject"], r["name"][:36], old, new))
    for ln in lines[old:old + 3]:
        print("      >", ln.strip()[:80])
