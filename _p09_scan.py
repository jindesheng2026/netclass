# -*- coding: utf-8 -*-
import sqlite3, json, re
from collections import Counter
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
rows = cur.execute("""SELECT id,resource_id,options,answer FROM questions
    WHERE qtype='choice' AND pickable=1""").fetchall()
print("choice pool:", len(rows))
cand = []
for qid, rid, opt, ans in rows:
    try:
        arr = json.loads(opt)
    except Exception:
        continue
    if not isinstance(arr, list) or len(arr) != 4:
        continue
    a, b, d, e = arr[0], arr[1], arr[2], arr[3]
    if "【IMG" in e:  # 带图选项另议
        continue
    # D 混入下一题/解析：含长汉字句
    han = len(re.findall(r"[\u4e00-\u9fff]", e))
    if han >= 6:
        continue
    lens = [len(x) for x in arr]
    if lens[3] <= max(16, (lens[0]+lens[1]+lens[2])/3*1.8):
        continue
    # D 内加号 >=3 或数字单元重复
    plus = e.count("+") + e.count("−") + e.count("-")
    toks = re.findall(r"\d+\s*\d*", e)
    dup = [t for t, n in Counter(toks).items() if n >= 2]
    if plus >= 3 or dup:
        # 前三项共享主数字（相似）
        nums_head = [set(re.findall(r"\d+", x)) for x in (a, b, d)]
        shared = len(nums_head[0] & nums_head[1] & nums_head[2])
        cand.append((qid, rid, ans, lens, shared, plus, dup, arr))
print("candidates:", len(cand))
json.dump([[x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7]] for x in cand],
          open(r"E:\jin\netclass\data\_p09_cand.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in cand[:40]:
    print("-"*28)
    print(x[0], "rid", x[1], "ans", x[2], "len", x[3], "shared", x[4], "plus", x[5], "dup", x[6])
    for y in x[7]:
        print("   ", repr(y[:75]))
