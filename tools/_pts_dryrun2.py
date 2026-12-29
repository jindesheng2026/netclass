import os, sys, re, json, sqlite3, collections, random
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT id, analysis, points FROM questions WHERE analysis LIKE '%考点%'").fetchall()

MARK = re.compile(r"[【\[]?\s*考点(?:定位)?\s*[】\]]?\s*[:：]?\s*")
STOP = re.compile(r"[。．\.\n；;]")
PRE = re.compile(r"^(本题考查了?|考查了?|本题主要考查了?|本题考察了?|考察了?)\s*")
BAD = ("解析版", "学生版", "页共", "微信公众号", "资料库", "解题关键", "相关知识",
       "难度较", "本题考查", "本题主要", "掌握", "学会", "理解并", "关键", "适合", "年级")

def extract(a):
    for m in MARK.finditer(a):
        rest = a[m.end():m.end()+80]
        e = STOP.search(rest)
        txt = rest[:e.start()] if e else rest
        txt = txt.strip(" \t\u3000：:；;，,|｜")
        txt = PRE.sub("", txt).strip()
        if "【" in txt or "】" in txt or "IMG:" in txt:
            continue
        if any(b in txt for b in BAD):
            continue
        if not (3 <= len(txt) <= 24):
            continue
        if re.match(r"^\d", txt):
            continue
        if re.search(r"[（(]\s*\d\s*[)）]", txt):
            continue
        if txt.endswith("：") or txt.endswith(":"):
            continue
        return txt
    return None

res = []
for q in rows:
    t = extract(q["analysis"] or "")
    if t:
        res.append((q["id"], t, q["points"]))
print("可抽出考点:", len(res), "/", len(rows))
tops = collections.Counter(t for _, t, _ in res)
print("不同考点文本:", len(tops))
print("最常见 15:")
for t, n in tops.most_common(15):
    print("   %3d  %s" % (n, t))
print()
random.seed(5)
for qid, t, p in random.sample(res, 12):
    print("#%s  考点=%r   points=%s" % (qid, t, p))
json.dump([{"id": qid, "kp": t} for qid, t, _ in res], open(r"data\_pts_dry.json", "w", encoding="utf-8"), ensure_ascii=False)
c.close()
