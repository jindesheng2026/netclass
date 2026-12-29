# -*- coding: utf-8 -*-
"""量化「编造答案区」的存量影响面：用旧版 detect_answer_start 抽样跑，统计
①有多少卷被切出一个答案区，②那刀之后还剩多少真题目，③这些卷实际有几道答案。
判「编造」：切点之后还有 >=3 个题号行（被切掉的真题），而这道卷 answer_count==0（切出来的段里一个答案都没有）。"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db
import parser
import textkit
from parser import NUM_LINE

N = int(sys.argv[1]) if len(sys.argv) > 1 else 300

# 旧版：把 D202 的否决块从函数源码里删掉
src = open(os.path.join(ROOT, "parser.py"), encoding="utf-8").read()
i = src.index("def detect_answer_start")
j = src.index("\ndef ", i + 10)
fn = src[i:j]
a = fn.index("                # 否决（D202）")
b = fn.index("                return i", a)
ns = dict(parser.__dict__)
exec(compile(fn[:a] + fn[b:], "<old_detect>", "exec"), ns)
old_fn = ns["detect_answer_start"]

rows = db.qall("""SELECT id,name,path,subject,parse_status,question_count,answer_count
                  FROM resources WHERE path IS NOT NULL AND path<>''
                    AND parse_status IN ('parsed','noanswer') ORDER BY RANDOM() LIMIT ?""", (N * 2,))

ok = skip = 0
cut = 0            # 旧版切出了答案区
fake = 0           # 编造：切点后还有真题，且本卷 answer_count=0
lost = 0           # 被切掉的题号行合计
samples = []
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
    ok += 1
    pos = old_fn(lines)
    if pos is None:
        continue
    cut += 1
    tail = sum(1 for x in lines[pos:] if NUM_LINE.match(x))
    if tail >= 3 and (r["answer_count"] or 0) == 0:
        fake += 1
        lost += tail
        if len(samples) < 10:
            samples.append((r, pos, tail, len(lines)))

print("抽样 %d 卷（跳过 %d）" % (ok, skip))
print("旧版切出答案区：%d 卷（%.1f%%）" % (cut, cut * 100.0 / max(ok, 1)))
print("其中「编造」：%d 卷（占抽样 %.1f%%），合计被切掉题号行 %d 道" %
      (fake, fake * 100.0 / max(ok, 1), lost))
print("按全库 33,817 份 parsed 外推：约 %d 卷 / %d 道题" %
      (int(33817 * fake / max(ok, 1)), int(33817 * lost / max(ok, 1))))
print()
for r, pos, tail, n in samples:
    print("  卷%d [%s] %s" % (r["id"], r["subject"], r["name"][:34]))
    print("     切在第 %d/%d 行，后面还有 %d 个题号行，本卷答案 0" % (pos, n, tail))
