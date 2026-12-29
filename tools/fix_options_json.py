"""修复 options 被水印清理破坏的 JSON，并改用逐项安全清洗。

1) 从留档 CSV 找回被破坏题的 options 原值并写回
2) 对全库 options：解析 JSON → 逐项清洗 → 重新序列化（结构永不破坏）
"""
import csv, json, sqlite3, os

DB = r"E:\jin\netclass\data\app.db"
BAK = r"E:\jin\netclass\data\export\机构水印_文本清理留档.csv"

import sys
sys.path.insert(0, r"E:\jin\netclass")
from tools.clean_watermark_text import clean

def restore(c):
    orig = {}
    if os.path.exists(BAK):
        with open(BAK, encoding="utf-8-sig", newline="") as f:
            for row in csv.reader(f):
                if len(row) >= 5 and row[2] == "options":
                    try:
                        qid = int(row[0])
                    except ValueError:
                        continue
                    if qid not in orig:
                        orig[qid] = row[3]
    bad = []
    for qid, opt in c.execute("SELECT id,options FROM questions WHERE options IS NOT NULL AND options<>'' AND options<>'[]'"):
        try:
            json.loads(opt)
        except Exception:
            bad.append(qid)
    fixed = 0
    for qid in bad:
        if qid in orig:
            c.execute("UPDATE questions SET options=? WHERE id=?", (orig[qid], qid))
            fixed += 1
    print("恢复 options 原值：%d / %d 题非法" % (fixed, len(bad)))
    return bad

def resafe(c):
    changed = 0
    cur = c.execute("SELECT id, options FROM questions WHERE options IS NOT NULL AND options<>'' AND options<>'[]'")
    while True:
        batch = cur.fetchmany(5000)
        if not batch:
            break
        for qid, opt in batch:
            try:
                arr = json.loads(opt)
            except Exception:
                continue
            if not isinstance(arr, list):
                continue
            newarr, hit = [], False
            for item in arr:
                if not isinstance(item, str):
                    newarr.append(item)
                    continue
                s, hits = clean(item)
                if hits:
                    hit = True
                newarr.append(s)
            if hit:
                c.execute("UPDATE questions SET options=? WHERE id=?",
                          (json.dumps(newarr, ensure_ascii=False), qid))
                changed += 1
    print("逐项安全清洗：改动 %d 题" % changed)

def main():
    c = sqlite3.connect(DB)
    restore(c)
    c.commit()
    resafe(c)
    c.commit()
    bad = []
    for qid, opt in c.execute("SELECT id,options FROM questions WHERE options IS NOT NULL AND options<>'' AND options<>'[]'"):
        try:
            json.loads(opt)
        except Exception:
            bad.append(qid)
    print("复检非法 options：%d" % len(bad))
    for q in bad[:10]:
        print("   ", q)

if __name__ == "__main__":
    main()
