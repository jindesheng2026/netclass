# -*- coding: utf-8 -*-
"""化学 noanswer 卷从同目录配对解析版补答案（规则 29e 的化学落地）。

2026-12-04 全量重解析后 710 卷「原卷版/考试版」变 noanswer —— 它们本来就没答案，
以前是靠配套解析版的答案撑着的。这里按「主干严格同名」重新配。
只改 answer/analysis/has_answer，不动 stem/options/images。
用法: python tools/chem_pair_answers.py [--apply]
"""
import os, re, sys, sqlite3, collections, datetime, csv, json

ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT); os.chdir(ROOT)
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv

VER = re.compile(r"[（(]\s*(原卷版|解析版|教师版|学生版|考试版|含答案|含解析|word版|可编辑|精编版|精品解析|扫描版|无答案|答案版)\s*[）)]")
PREFIX = re.compile(r"^(精品解析：|精品解析:|解析：)")
TAILN = re.compile(r"(_\d+)?$")


def trunk(path):
    b = os.path.splitext(os.path.basename(path))[0]
    b = PREFIX.sub("", b)
    b = VER.sub("", b)
    b = TAILN.sub("", b)
    return re.sub(r"[\s　()（）\[\]【】\-—_·、,，.。]+", "", b)


def key_of(stem):
    s = re.sub(r"【(?:IMG|FIG):[^】]*】", "", stem or "")
    s = re.sub(r"\s+", "", s)
    return s[:16] if len(s) >= 16 else s


c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
noans = c.execute("""select id,path,name from resources
    where subject='化学' and parse_status='noanswer' and dup_of is null""").fetchall()
print("化学 noanswer 卷 %d" % len(noans))

# 解析版索引：主干 -> rid（取答案最多的那卷）
pool = {}
for r in c.execute("""select id, path, answer_count from resources
    where subject='化学' and parse_status='parsed' and dup_of is null and answer_count>0"""):
    k = trunk(r["path"])
    if len(k) < 6:
        continue
    if k not in pool or (r["answer_count"] or 0) > pool[k][1]:
        pool[k] = (r["id"], r["answer_count"] or 0)
print("可用解析版 %d 卷" % len(pool))

def load(rid):
    return c.execute("select id, seq, qtype, stem, options from questions where resource_id=? order by seq", (rid,)).fetchall()

done, skip = [], []
for r in noans:
    k = trunk(r["path"])
    src = pool.get(k)
    if not src:
        skip.append((r["id"], r["name"], "无同名解析版")); continue
    mine = load(r["id"]); theirs = load(src[0])
    if not mine or not theirs:
        skip.append((r["id"], r["name"], "题量为0")); continue
    idx = {}
    for t in theirs:
        kk = key_of(t["stem"])
        if len(kk) >= 10:
            idx.setdefault(kk, []).append(t)
    pairs, used = [], set()
    for q in mine:
        kk = key_of(q["stem"])
        if len(kk) < 10:
            continue
        cands = [t for t in idx.get(kk, []) if t["id"] not in used]
        if len(cands) != 1:
            continue
        t = cands[0]
        a = (c.execute("select answer, analysis from questions where id=?", (t["id"],)).fetchone())
        a, na = (a["answer"] or "").strip(), (a["analysis"] or "").strip()
        if not a and not na:
            continue
        if q["qtype"] == "choice":
            if not (a and a.upper() in "ABCDEFG" and len(a) <= 2):
                continue
        used.add(t["id"])
        pairs.append((q["id"], a, na))
    rate = len(pairs) / max(len(mine), 1)
    if rate < 0.3:
        skip.append((r["id"], r["name"], "配上率%.0f%%<30%%" % (rate * 100))); continue
    done.append((r, src[0], len(mine), pairs, rate))

print("\n可补 %d 卷，跳过 %d 卷" % (len(done), len(skip)))
print("跳过原因：", collections.Counter(x[2].split("%")[0][:8] for x in skip).most_common(5))
tot = sum(len(x[3]) for x in done)
print("预计补题 %d" % tot)
for r, sid, n, pairs, rate in done[:6]:
    print("  #%s %-40s 库内%3d 补%3d (%.0f%%) ← 解析版#%s" % (r["id"], r["name"][:38], n, len(pairs), rate * 100, sid))

if not APPLY:
    print("\n[dry-run] 加 --apply 写入")
    raise SystemExit

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for r, sid, n, pairs, rate in done:
    for qid, a, na in pairs:
        if a:
            c.execute("update questions set answer=?, has_answer=1 where id=?", (a, qid))
        if na:
            c.execute("update questions set analysis=? where id=?", (na, qid))
        log.append([qid, "配对补答案(化学,配套#%s)" % sid, "", (a or na)[:200], 0, ts])
    c.execute("""update resources set answer_count=(select count(*) from questions where resource_id=? and has_answer=1)
                 where id=?""", (r["id"], r["id"]))
c.commit()
with open(os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv"), "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("已补 %d 卷 %d 题" % (len(done), len(log)))
