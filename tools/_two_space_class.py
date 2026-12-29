"""②类双空格 205 条按形态分类，判断哪些是垃圾、哪些是解析漏字"""
import sqlite3, os, re, collections, csv
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("""select q.id, q.resource_id, q.seq, q.qtype, q.stem, r.ext, r.name, r.path
   from questions q join resources r on q.resource_id=r.id
   where q.stem like '%  %' and q.pickable=1""").fetchall()

CJK = re.compile(r"[\u4e00-\u9fa5]")

def cls(s):
    s = s or ""
    n = len(s)
    cjk = len(CJK.findall(s))
    # 单字母/数字符号杂糅：空格多、汉字少
    tokens = s.split()
    junk = sum(1 for t in tokens if len(t) <= 2 and not CJK.search(t))
    if n and cjk / max(n, 1) < 0.15 and junk >= 4:
        return "A_OCR乱码"
    if re.search(r"[|｜].*[|｜]", s):
        return "D_表格竖线"
    if "\n" in s:
        return "C_换行断裂"
    if junk >= 3 and cjk > 10:
        return "B_公式区空格"
    if CJK.search(s):
        return "E_中文缺字"
    return "F_其它"

cnt = collections.Counter()
bucket = collections.defaultdict(list)
for r in rows:
    k = cls(r["stem"])
    cnt[k] += 1
    bucket[k].append(r)

print("形态分布：", cnt.most_common())
print("按 ext：", collections.Counter(r["ext"] for r in rows).most_common())
out = os.path.join(r"E:\jin\netclass\data\export", "双空格_分类.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "resource_id", "seq", "qtype", "形态", "ext", "卷名", "path", "stem"])
    for k in sorted(bucket):
        for r in bucket[k]:
            w.writerow([r["id"], r["resource_id"], r["seq"], r["qtype"], k, r["ext"], r["name"],
                        r["path"], (r["stem"] or "").replace("\n", "⏎")[:600]])
print("明细 ->", out)
for k in sorted(bucket):
    print("\n=== %s（%d 条）样本 2" % (k, len(bucket[k])))
    for r in bucket[k][:2]:
        s = (r["stem"] or "").replace("\n", "⏎")
        i = s.find("  ")
        print("  #%s seq=%s %s" % (r["id"], r["seq"], r["ext"]))
        print("    ...%s【  】%s..." % (s[max(0, i - 60):i], s[i:i + 70]))
