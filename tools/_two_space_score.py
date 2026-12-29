"""双空格题可读性打分：区分真 OCR 垃圾 vs 公式错乱 vs 只是空格"""
import sqlite3, os, re, collections
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("""select q.id qid, q.seq, q.stem, r.ext from questions q join resources r on q.resource_id=r.id
   where q.stem like '%  %' and q.pickable=1""").fetchall()

def score(s):
    s = s or ""
    runs = re.findall(r"[\u4e00-\u9fa5]+", s)
    if not runs:
        return 0, 0, 0
    avg = sum(len(x) for x in runs) / len(runs)
    cjk = len(re.findall(r"[\u4e00-\u9fa5]", s))
    ratio = cjk / max(len(s), 1)
    return avg, ratio, len(runs)

buckets = collections.defaultdict(list)
for r in rows:
    avg, ratio, nr = score(r["stem"])
    if avg < 2.0 and ratio < 0.35:
        k = "1_垃圾"
    elif avg < 2.6:
        k = "2_可疑"
    else:
        k = "3_可读"
    buckets[k].append((r, avg, ratio))
for k in sorted(buckets):
    print("%s %d" % (k, len(buckets[k])))
print()
for k in sorted(buckets):
    print("=== %s 样本 3（avg/ratio）" % k)
    for r, avg, ratio in buckets[k][:3]:
        print("  #%s %.2f/%.2f %s | %s" % (r["qid"], avg, ratio, r["ext"], (r["stem"] or "")[:110].replace("\n", "⏎")))
