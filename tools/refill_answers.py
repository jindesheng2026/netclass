"""回填答案：PDF/docx 原卷「参考答案与试题解析」段按题号+题干指纹双校验，先 dry-run。"""
import sqlite3, re, os, sys, json, datetime, difflib

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\题库体检_修复留档.csv"
APPLY = "--apply" in sys.argv

import fitz
import docx

c = sqlite3.connect(DB)
pend = c.execute("""select q.id, q.resource_id, q.seq, q.stem, q.qtype, q.options from questions q
  where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''""").fetchall()
print("待补 %d 条，题型 %s" % (len(pend), __import__("collections").Counter(x[4] for x in pend).most_common()))

res = {r[0]: (r[1], (r[2] or "").lower()) for r in
       c.execute("select id, path, ext from resources") }
byres = {}
for x in pend:
    byres.setdefault(x[1], []).append(x)


def norm(s):
    return re.sub(r"[\s\W_]+", "", s or "")


def get_text(path, ext):
    try:
        if ext == ".pdf":
            d = fitz.open(path)
            return "\n".join(p.get_text() for p in d)
        if ext == ".docx":
            return "\n".join(p.text for p in docx.Document(path).paragraphs)
    except Exception:
        return None
    return None


SPLIT = re.compile(r"(?m)^\s*(\d{1,3})\s*[．.、]\s*")
ANS_L = re.compile(r"故选\s*[：:]?\s*([A-H])|答案\s*[：:]\s*([A-H])\b|^\s*([A-H])\s*$")
TAIL = re.compile(r"(?:故?选\s*[：:]?\s*([A-H])|答案\s*[：:]\s*([A-H]))\s*$")

STRIP_PRE = re.compile(r"^[\s　:：、.．]*(?:明确|解析|分析|解答|答案|答|解|点拨|点评)\s*[：:]?\s*")
BOILER = re.compile(r"^【(考点|分析|专题|点评|难度|点睛)】")
BAD_FORMULA = re.compile(r"(?:[＝=＋+\-－×÷]\s*[，,。；;、）)]|[，,（(]\s*[＝=＋+]|[＝=]\s*[＝=]|≤\s*[，,])")


def tail_after_stem(body, stem):
    anchor = re.sub(r"\s+", "", stem or "")[-18:]
    if len(anchor) < 8:
        return body
    b2 = re.sub(r"\s+", "", body)
    i = b2.find(anchor)
    if i < 0:
        anchor = anchor[-10:]
        i = b2.find(anchor) if len(anchor) >= 8 else -1
    if i < 0:
        return body
    want = i + len(anchor)
    cnt = 0
    for j, ch in enumerate(body):
        if not ch.isspace():
            if cnt == want:
                return body[j:]
            cnt += 1
    return ""


def ok_quality(ans):
    body = re.sub(r"\s+", "", ans or "")
    if re.fullmatch(r"[A-H]", body):
        return True
    if len(body) < 2:
        return False
    if BAD_FORMULA.search(ans):
        return False
    return True


def pick_answer(body, stem, qtype):
    tail = tail_after_stem(body, stem)
    cand = (tail or body).strip()
    if qtype == "judge":
        m = re.search(r"(?:原题|这种|此|该)?说法\s*(?:是)?\s*[（(]?\s*(正确|错误)", cand)
        if m:
            return m.group(1)
        m = re.search(r"原题说法(正确|错误)|故(正确|错误)", cand)
        if m:
            return next(x for x in m.groups() if x)
    if qtype == "choice":
        m = re.search(r"[（(]\s*([A-H])\s*[）)]", tail or "") or \
            re.search(r"故选\s*[：:]?\s*([A-H])|答案\s*[：:]\s*([A-H])", body)
        if m:
            g = next((x for x in m.groups() if x), None)
            if g:
                return g
        m = re.search(r"[（(]\s*([A-H])\s*[）)]", stem or "")
        if m:
            return m.group(1)
        return None
    m = re.search(r"【解答】\s*(?:解\s*[：:])?(.{4,600}?)(?:\s*【点睛】|\s*【点评】|\s*【分析】|$)", cand, re.S)
    if m:
        return ("解：" + m.group(1)).strip()
    t = STRIP_PRE.sub("", cand)
    t = BOILER.sub("", t).strip()
    if not t:
        m = re.search(r"[（(]\s*([A-H])\s*[）)]", stem or "")
        if m and qtype in ("choice", "solve"):
            return m.group(1)
        return None
    if t == cand.strip():
        return None
    t = re.split(r"\n\s*答案\s*[：:]\s*[．.。；;、]?\s*$", t)[0].strip()
    t = re.split(r"\n\s*\n", t)[0].strip()
    t = re.sub(r"\s*答案\s*[：:]\s*[．.。；;、]?\s*$", "", t).strip()
    t = re.sub(r"^\d{1,3}\s*[．.、]\s*(?:[（(]\s*\d+\s*分\s*[）)])?\s*", "", t).strip()
    if len(t) < 2:
        return None
    return t[:600]


def parse_key(t):
    m = re.search(r"参考答案|答案与解析|【答案】", t)
    if not m:
        return {}
    seg = t[m.start():]
    parts = SPLIT.split(seg)
    out = {}
    if len(parts) < 3:
        return out
    for i in range(1, len(parts) - 1, 2):
        no = int(parts[i]); body = parts[i + 1].strip()
        out[no] = body[:1200]
    return out


filled, miss = [], []
for rid, items in byres.items():
    path, ext = res.get(rid, ("", ""))
    if ext not in (".pdf", ".docx") or not os.path.exists(path):
        continue
    t = get_text(path, ext)
    if not t:
        continue
    key = parse_key(t)
    if not key:
        continue
    for qid, r_, seq, stem, qt, opts in items:
        body = key.get(seq)
        if not body:
            continue
        a, b = norm(stem)[:28], norm(body)[:28]
        if not a:
            continue
        sim = difflib.SequenceMatcher(None, a, b).ratio()
        if sim < 0.62:
            continue
        ans = pick_answer(body, stem, qt)
        if ans and ok_quality(ans):
            filled.append((qid, r_, seq, qt, ans, sim))
        else:
            miss.append((qid, qt))

print("可用指纹匹配并取到答案 %d 条（选择 %d 解答 %d）"
      % (len(filled), sum(1 for f in filled if f[3] == "choice"), sum(1 for f in filled if f[3] != "choice")))
print("匹配上但没取到答案 %d 条" % len(miss))
for f in filled[:6]:
    print("  #%s seq=%s %s sim=%.2f |%s|" % (f[0], f[2], f[3], f[5], f[4][:60].replace("\n", " ")))

if not APPLY:
    print("\n[dry-run]")
    sys.exit()

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for qid, rid, seq, qt, ans, sim in filled:
    c.execute("update questions set answer=?, has_answer=1, cond_reason=NULL where id=?", (ans, qid))
    log.append([qid, "回原卷补答案(sim=%.2f)" % sim, "", ans, 0, ts])
c.commit()
with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
    __import__("csv").writer(f).writerows(log)
print("已补 %d 条" % len(log))
