import os, sys, re, json, sqlite3, collections, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")
rows = c.execute("SELECT id, analysis, points FROM questions WHERE analysis LIKE '%考点%'").fetchall()

MARK = re.compile(r"[【\[]?\s*考点(?:定位)?\s*[】\]]?\s*[:：]?\s*")
STOP = re.compile(r"[。．\.\n；;]")
PRE = re.compile(r"^(本题考查了?|考查了?|本题主要考查了?|本题考察了?|考察了?)\s*")
TAGPRE = re.compile(r"^[A-Za-z]{1,4}\s*[:：]\s*")
BAD = ("解析版","学生版","页共","微信公众号","资料库","解题关键","相关知识","难度较",
       "本题考查","本题主要","掌握","学会","理解并","关键","适合","年级","强知识",
       "主要出现","题型","分值","考点归纳","知识点")
BADSTART = ("的","和","与","及","是","在","有","为","把","对")

def extract(a):
    for m in MARK.finditer(a):
        rest = a[m.end():m.end()+80]
        e = STOP.search(rest)
        end = m.end() + (e.end() if e else len(rest))
        txt = rest[:e.start()] if e else rest
        txt = txt.strip(" \t\u3000：:；;，,|｜")
        txt = TAGPRE.sub("", txt)
        txt = PRE.sub("", txt).strip()
        if "【" in txt or "】" in txt or "IMG:" in txt: continue
        if any(b in txt for b in BAD): continue
        if txt.startswith(BADSTART): continue
        if not (3 <= len(txt) <= 24): continue
        if re.match(r"^\d", txt): continue
        if re.search(r"[（(]\s*\d\s*[)）]", txt): continue
        if txt.endswith("：") or txt.endswith(":"): continue
        return txt, m.start(), end
    return None, None, None

plan = []
for q in rows:
    t, s, e = extract(q["analysis"] or "")
    if t:
        plan.append((q["id"], t, s, e, q["analysis"], q["points"]))

print("过滤后可用:", len(plan), "/", len(rows))
print("不同考点:", len(set(p[1] for p in plan)))
tops = collections.Counter(p[1] for p in plan).most_common(10)
for t, n in tops:
    print("   %3d  %s" % (n, t))

bak = []
changed = 0
for qid, kp, s, e, ana, pts in plan:
    try:
        arr = json.loads(pts or "[]")
    except Exception:
        arr = []
    if kp in arr:
        continue
    new_ana = ana[:s] + "" + ana[e:]
    new_ana = re.sub(r"\n{3,}", "\n\n", new_ana).strip()
    bak.append({"id": qid, "points": pts, "analysis": ana})
    c.execute("UPDATE questions SET points=?, analysis=? WHERE id=?",
              (json.dumps(arr + [kp], ensure_ascii=False), new_ana, qid))
    changed += 1
c.commit()
p = r"data/backup/考点搬points_%s.json" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("已写库:", changed, "题；备份:", p)
c.close()
