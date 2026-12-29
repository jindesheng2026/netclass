# -*- coding: utf-8 -*-
import sqlite3, json, re
from collections import Counter
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
rows = cur.execute("""SELECT id,resource_id,options,answer,stem FROM questions
    WHERE qtype='choice' AND pickable=1""").fetchall()
print("choice pool:", len(rows))
BUCKETS = {"formula_merge": [], "next_q": [], "equation": [], "long_expr": [], "other": []}
JUNK = ["巩固", "判断", "选择", "填空", "解答", "本题", "页 ", "页2", "小节", "考点", "如图", "下列", "下列各", "元．", "解析", "故选", "练习", "例题", "【IMG"]
for qid, rid, opt, ans, stem in rows:
    try:
        arr = json.loads(opt)
    except Exception:
        continue
    if not isinstance(arr, list) or len(arr) != 4:
        continue
    a, b, d, e = arr
    lens = [len(x) for x in arr]
    if lens[3] <= max(16, (lens[0]+lens[1]+lens[2])/3*1.8):
        continue
    han = len(re.findall(r"[\u4e00-\u9fff]", e))
    plus = e.count("+") + e.count("−") + e.count("-")
    toks = re.findall(r"\d+", e)
    dup = [t for t, n in Counter(toks).items() if n >= 2]
    rec = (qid, rid, ans, lens, arr, stem[:60])
    if "{" in e or "｛" in e:
        BUCKETS["equation"].append(rec); continue
    if han >= 2 or any(k in e for k in JUNK):
        BUCKETS["next_q"].append(rec); continue
    if han == 0 and (plus >= 3 or dup):
        # 前三项共享数字主体？
        na = set(re.findall(r"\d+", a)); nb = set(re.findall(r"\d+", b)); nc = set(re.findall(r"\d+", d))
        shared = na & nb & nc
        if shared or len(dup) >= 2:
            BUCKETS["formula_merge"].append(rec)
        else:
            BUCKETS["long_expr"].append(rec)
    else:
        BUCKETS["other"].append(rec)
for k, v in BUCKETS.items():
    print(k, len(v))
json.dump({k: [[x[0], x[1], x[2], x[3], x[4], x[5]] for x in v] for k, v in BUCKETS.items()},
          open(r"E:\jin\netclass\data\_p10_buckets.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("="*30, "formula_merge detail")
for x in BUCKETS["formula_merge"][:60]:
    print("-"*24)
    print(x[0], "rid", x[1], "ans", x[2], "len", x[3])
    for y in x[4]:
        print("   ", repr(y[:70]))
