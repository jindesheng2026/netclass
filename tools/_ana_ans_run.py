# -*- coding: utf-8 -*-
"""无答案题「解析内嵌答案」抽取并写库（严格版）
判据：
 1. 只处理 has_answer=0 且 answer 为空的题
 2. 故选/故答案为：仅收选择题（qtype=choice/multi 且有选项），抽出的字母必须在选项里
 3. 【答案】/答案：/答案为：：正文 1~60 字，不含解析词，不回抄题干
 4. 正文若是纯图片标记，图必须在盘上存在（否则弃）
 5. 写入前按题干 30 字 + 答案最短判定再筛一遍；写库落全量备份，逐条复核
用法：python tools\_ana_ans_run.py [--write]
"""
import os, re, sys, json, sqlite3, csv, collections
from datetime import datetime
os.chdir(r"E:\jin\netclass")
WRITE = "--write" in sys.argv

MARK = re.compile(r"【(答案|分析|详解|点睛|解答|解析|小问\d*|证明|点评|踩分点|考点|专题|难度|题型|来源|思路|方法|规律)】")
BAREMARK = re.compile(r"^【[^】]{1,8}】$")
IMGONLY = re.compile(r"^(【IMG:[^】]+】\s*)+$")
IMGREF = re.compile(r"【IMG[:：]\s*([^】\s]+?)\s*】")
BAD_WORDS = ("解析", "分析", "详解", "由题意", "∵", "证明",
             "根据", "如图", "题意", "画", "图", "设", "已知", "所以", "因此", "计算", "解：", "答：")
BAD_SEG = re.compile(r"[（(]\s*[2-9２-９二三四五六七八九]\s*[）)]")
LEADPUNCT = "。．.、，,；;：: 　"

def take_after(text, i):
    rest = text[i:]
    m = MARK.search(rest)
    if m:
        rest = rest[:m.start()]
    return rest.split("\n\n")[0]

def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()

def extract(a):
    a = (a or "").strip()
    if not a:
        return None
    for pat, rule in ((r"^【\s*答案\s*】\s*", "答案标记"), (r"^答案\s*[:：]\s*", "答案冒号")):
        m = re.match(pat, a)
        if m:
            body = clean(take_after(a, m.end())).lstrip("：: " + LEADPUNCT)
            if body:
                return rule, body
    m = re.search(r"故答案为\s*[:：]\s*", a)
    if m:
        body = clean(take_after(a, m.end())).lstrip(LEADPUNCT)
        if body:
            return "故答案为", body
    m = re.search(r"故选\s*[:：]?\s*([A-DＡ-Ｄ][A-DＡ-Ｄ、，,\s]*)", a)
    if m:
        letters = re.sub(r"[^A-DＡ-Ｄ]", "", m.group(1))
        if letters:
            return "故选", letters
    ms = list(re.finditer(r"答案为\s*[:：]\s*", a))
    if ms:
        body = clean(take_after(a, ms[-1].end())).lstrip(LEADPUNCT)
        if body:
            return "答案为", body
    return None

def opt_letters(options):
    try:
        op = json.loads(options or "[]")
    except Exception:
        return set()
    out = set()
    for x in op:
        if isinstance(x, dict):
            k = str(x.get("key") or x.get("label") or "")[:1]
        else:
            k = str(x)[:1]
        if k:
            out.add(k.upper())
    return out

dir_cache = {}
def has_img(rid, fn):
    if rid not in dir_cache:
        d = os.path.join("data/media", str(rid))
        dir_cache[rid] = set(os.listdir(d)) if os.path.isdir(d) else set()
    root = os.path.splitext(fn)[0]
    return fn in dir_cache[rid] or (root + ".png") in dir_cache[rid]

conn = sqlite3.connect(r"data/app.db", timeout=120)
conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.resource_id rid, q.seq, q.stem, q.options, q.qtype, q.answer, q.analysis, r.subject
                       FROM questions q JOIN resources r ON r.id=q.resource_id
                       WHERE q.has_answer=0 AND q.analysis IS NOT NULL AND LENGTH(q.analysis)>=6
                             AND (q.answer IS NULL OR TRIM(q.answer)='')""").fetchall()
print("待查题", len(rows))

stat = collections.Counter()
cand = []
for r in rows:
    got = extract(r["analysis"])
    if not got:
        stat["无信号"] += 1
        continue
    rule, body = got
    # 选择题规则：抽出的字母必须落在实际选项里（题型列不可靠，用选项本身做证据）
    if rule in ("故选",):
        opts = opt_letters(r["options"])
        if not opts:
            stat["弃:无选项"] += 1
            continue
        if not set(body.upper()) <= opts:
            stat["弃:字母不在选项"] += 1
            continue
    if len(body) > 60:
        stat["弃:过长"] += 1
        continue
    if not body.strip(LEADPUNCT):
        stat["弃:无实义"] += 1
        continue
    if BAREMARK.match(body.strip()):
        stat["弃:只剩标记"] += 1
        continue
    if IMGONLY.match(body):
        names = IMGREF.findall(body)
        if not names or not all(has_img(str(r["rid"]), n) for n in names):
            stat["弃:图片缺"] += 1
            continue
        stat["可抽:纯图答案"] += 1
    else:
        if any(w in body for w in BAD_WORDS):
            stat["弃:含解析词"] += 1
            continue
        if BAD_SEG.search(body):
            stat["弃:多小问段"] += 1
            continue
        if len(body) > 24:
            stat["弃:过长文字"] += 1
            continue
        stat["可抽:文字答案"] += 1
    s = re.sub(r"\s+", "", r["stem"] or "")
    b = re.sub(r"\s+", "", body)
    if s and b and (s[:30] == b[:30] or (len(b) >= 8 and b in s)):
        stat["弃:题干回抄"] += 1
        continue
    cand.append({"qid": r["id"], "rid": r["rid"], "seq": r["seq"], "subject": r["subject"] or "",
                 "qtype": r["qtype"], "rule": rule, "answer": body})

print(dict(stat))
print("候选", len(cand))
bysub = collections.Counter(c["subject"] for c in cand)
print("按学科：", dict(bysub.most_common(14)))
byrule = collections.Counter(c["rule"] for c in cand)
print("按规则：", dict(byrule))

if WRITE and cand:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    bp = r"data\backup\解析抽答案_%s.json" % ts
    os.makedirs("data/backup", exist_ok=True)
    json.dump(cand, open(bp, "w", encoding="utf-8"), ensure_ascii=False)
    conn.execute("BEGIN")
    for c in cand:
        conn.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (c["answer"], c["qid"]))
    conn.commit()
    ok = 0
    for c in cand:
        got = conn.execute("SELECT answer, has_answer FROM questions WHERE id=?", (c["qid"],)).fetchone()
        ok += 1 if (got[0] or "") == c["answer"] and got[1] == 1 else 0
    print("落库复核 %d / %d" % (ok, len(cand)))
    rids = sorted({c["rid"] for c in cand})
    for rid in rids:
        n = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (rid,)).fetchone()[0]
        conn.execute("UPDATE resources SET answer_count=? WHERE id=?", (n, rid))
    conn.commit()
    print("重算卷级 answer_count", len(rids), "卷")
    with open(r"data\export\解析抽答案_明细.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["题目id", "试卷rid", "题号", "学科", "题型", "判据", "抽到答案"])
        for c in cand:
            w.writerow([c["qid"], c["rid"], c["seq"], c["subject"], c["qtype"], c["rule"], c["answer"]])
    print("备份", bp)
