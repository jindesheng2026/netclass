import os, sys, re, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")
bak = json.load(open(r"data\backup\考点搬points_20261208_120416.json", encoding="utf-8"))
# 1. 回滚到搬动前
for x in bak:
    c.execute("UPDATE questions SET points=?, analysis=? WHERE id=?", (x["points"], x["analysis"], x["id"]))
c.commit()
print("已回滚 %d 题到搬动前" % len(bak))

MARK = re.compile(r"[【\[]?\s*考点(?:定位)?\s*[】\]]?\s*[:：]?\s*")
STOP = re.compile(r"[。．\.\n]")
PRE = re.compile(r"^(本题考查了?|考查了?|本题主要考查了?|本题考察了?|考察了?)\s*")
TAGPRE = re.compile(r"^[A-Za-z]{1,4}\s*[:：]\s*")
BAD = ("解析版","学生版","页共","微信公众号","资料库","解题关键","相关知识","难度较",
       "本题考查","本题主要","掌握","学会","理解并","关键","适合","年级","强知识",
       "主要出现","题型","分值","考点归纳","知识点")
BADSTART = ("的","和","与","及","是","在","有","为","把","对","；",";")

def good(t):
    if not t or any(b in t for b in BAD): return False
    if t.startswith(BADSTART): return False
    if not (3 <= len(t) <= 24): return False
    if re.match(r"^\d", t): return False
    if re.search(r"[（(]\s*\d\s*[)）]", t): return False
    if t.endswith("：") or t.endswith(":"): return False
    if "【" in t or "】" in t or "IMG:" in t: return False
    return True

def extract(a):
    """返回 (考点列表, 起点, 终点)"""
    for m in MARK.finditer(a):
        rest = a[m.end():m.end()+160]
        e = STOP.search(rest)
        end = m.end() + (e.end() if e else len(rest))
        body = rest[:e.start()] if e else rest
        body = body.replace("|", "；").replace("｜", "；")
        parts = re.split(r"[；;、]", body)
        kps = []
        for p in parts:
            p = TAGPRE.sub("", p.strip(" \t\u3000：:，,|")).strip()
            p = PRE.sub("", p).strip()
            if good(p) and p not in kps:
                kps.append(p)
        if kps:
            return kps, m.start(), end
    return None, None, None

rows = [(x["id"], x["analysis"], x["points"]) for x in bak]
plan = []
for qid, ana, pts in rows:
    kps, s, e = extract(ana)
    if kps:
        plan.append((qid, kps, s, e, ana, pts))
print("可抽（多考点拆分）:", len(plan), "/", len(rows))

bak2 = []
wrote = 0
tags_added = 0
for qid, kps, s, e, ana, pts in plan:
    try:
        arr = json.loads(pts or "[]")
    except Exception:
        arr = []
    add = [k for k in kps if k not in arr]
    if not add:
        continue
    bak2.append({"id": qid, "points": pts, "analysis": ana})
    new_ana = re.sub(r"\n{3,}", "\n\n", (ana[:s] + ana[e:])).strip()
    c.execute("UPDATE questions SET points=?, analysis=? WHERE id=?",
              (json.dumps(arr + add, ensure_ascii=False), new_ana, qid))
    wrote += 1
    tags_added += len(add)
c.commit()
print("重写 %d 题，新增考点标签 %d 个" % (wrote, tags_added))
p = r"data/backup/考点搬points_v2_%s.json" % "20261208_121150"
json.dump(bak2, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("备份 v2:", p)
c.close()
