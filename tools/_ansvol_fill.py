# -*- coding: utf-8 -*-
"""[1] A 类答案卷回填（默认 dry，--write 才落库）。
只回填「学生卷该题答案为空」且「答案卷抽到了该题号」的题；学生卷 id/seq 一律不动。
"""
import sqlite3, sys, os, re, csv, json, shutil, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

WRITE = "--write" in sys.argv
DB = r"data\app.db"
c = sqlite3.connect(DB, timeout=30)
c.row_factory = sqlite3.Row

PAIR_INLINE = re.compile(r'[（(]?\s*(\d{1,3})\s*[.．、]\s*([A-E]{1,6})(?![A-Za-z0-9])')
PAIR_MARK = re.compile(r'(\d{1,3})\s*[.．、]\s*【\s*答\s*案\s*】\s*([A-E]{1,6})(?![A-Za-z0-9])')
RANGE = re.compile(r'(\d{1,3})\s*[-—~至到]\s*(\d{1,3})\s*[：:、]?\s*([A-E]{2,24})(?![A-Za-z])')
TABLE_HEAD = re.compile(r'^\s*题\s*号\s*[：:]?\s*((?:\d{1,3}[\s、,，]*)+)$')
TABLE_ANS = re.compile(r'^\s*答\s*案\s*[：:]?\s*((?:[A-E]{1,6}[\s、,，]*)+)$')
ANS_HEAD = re.compile(r'^\s*(参考答案|答案与解析|参考答案与解析|答案及解析|答案)\s*[：:]?\s*$')


def pull(lines):
    d, st = {}, 0
    for i, ln in enumerate(lines):
        if ANS_HEAD.match(ln.strip()) and i > len(lines) * 0.25:
            st = i
            break
    body = lines[st:] if st else lines
    for i, ln in enumerate(body):
        s = ln.strip()
        if not s:
            continue
        m = TABLE_HEAD.match(s)
        if m and i + 1 < len(body):
            nums = [int(x) for x in re.findall(r'\d{1,3}', m.group(1))]
            nxt = TABLE_ANS.match(body[i + 1].strip())
            if nxt and len(nums) >= 3:
                for n, a in zip(nums, re.findall(r'[A-E]{1,6}', nxt.group(1))):
                    d.setdefault(n, a)
                continue
        for m in RANGE.finditer(s):
            a, b, letters = int(m.group(1)), int(m.group(2)), m.group(3)
            if 0 < b - a + 1 == len(letters) and len(letters) <= 20:
                for k, ch in enumerate(letters):
                    d.setdefault(a + k, ch)
                break
        for m in PAIR_MARK.finditer(s):
            if len(m.group(2)) <= 4:
                d[int(m.group(1))] = m.group(2)
        for m in PAIR_INLINE.finditer(s):
            if len(m.group(2)) <= 4:
                d[int(m.group(1))] = m.group(2)
    return d


rows = [r for r in csv.DictReader(open(r"data\export\答案卷配对_严选.csv", encoding="utf-8-sig"))
        if r["mode"] == "A"]
print("A 类卷对:", len(rows))

plan, missed = [], 0
for p in rows:
    a = c.execute("SELECT path,name FROM resources WHERE id=?", (int(p["ans_rid"]),)).fetchone()
    try:
        lines, _ = extract_text_lines(a["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception:
        continue
    d = pull(lines)
    qs = c.execute("SELECT id,seq,stem,answer FROM questions WHERE resource_id=? ORDER BY seq",
                   (int(p["std_rid"]),)).fetchall()
    for q in qs:
        if (q["answer"] or "").strip():
            continue
        ans = d.get(q["seq"])
        if not ans:
            missed += 1
            continue
        plan.append({"qid": q["id"], "rid": int(p["std_rid"]), "seq": q["seq"],
                     "answer": ans, "src_rid": int(p["ans_rid"]),
                     "stem": (q["stem"] or "")[:40]})

print("待写 %d 条 / 抽到卷内但题号对不上 %d" % (len(plan), missed))
byvol = {}
for x in plan:
    byvol.setdefault(x["rid"], 0)
    byvol[x["rid"]] += 1
print("涉及学生卷:", len(byvol))
if not WRITE:
    for x in plan[:10]:
        print("  rid%s seq%s -> %s" % (x["rid"], x["seq"], x["answer"]))
    print("(dry)")
    sys.exit()

bak = r"data\backup\答案卷回填_%s.json" % time.strftime("%Y%m%d_%H%M%S")
json.dump(plan, open(bak, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("备份:", bak)

c.execute("BEGIN")
for x in plan:
    c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=? AND trim(coalesce(answer,''))=''",
              (x["answer"], x["qid"]))
for rid in byvol:
    n = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (rid,)).fetchone()[0]
    c.execute("UPDATE resources SET answer_count=? WHERE id=?", (n, rid))
    c.execute("UPDATE resources SET parse_status='parsed' WHERE id=? AND parse_status='noanswer' AND ?>=1",
              (rid, n))
c.commit()
print("写完。逐卷答案数已重算")
