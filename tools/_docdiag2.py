"""看「匹配上但取不到」335 条的 body 到底有没有答案"""
import sqlite3, re, os, sys, difflib, random
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.argv.append("--nodry")
import textkit, docx

DB = os.path.join(ROOT, "data", "app.db")
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
pend = [dict(r) for r in c.execute("""
    select q.id qid, q.resource_id rid, q.seq, q.stem, q.qtype, r.path
    from questions q join resources r on q.resource_id=r.id
    where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''
      and r.ext='.doc'""")]

def norm(s): return re.sub(r"[\s\W_]+", "", s or "")

def doc_text(path):
    dx = textkit.convert_doc(path, os.path.join(ROOT, "data", "_doc_cache"))
    d = docx.Document(dx)
    out = [p.text for p in d.paragraphs]
    for tb in d.tables:
        for row in tb.rows:
            out.append(" | ".join(x.text.strip() for x in row.cells))
    return "\n".join(out)

SPLIT = re.compile(r"(?m)^\s*(\d{1,3})\s*[．.、]\s*")
KEY_RE = re.compile(r"参考答案|答案与解析|【答案】|答案：")

def parse_key(t):
    m = KEY_RE.search(t)
    if not m: return {}
    seg = t[m.start():]
    parts = SPLIT.split(seg)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        try: no = int(parts[i])
        except Exception: continue
        out[no] = parts[i + 1].strip()[:1200]
    return out

byres = {}
for x in pend: byres.setdefault(x["rid"], []).append(x)

def tail_after_stem(body, stem):
    anchor = re.sub(r"\s+", "", stem or "")[-18:]
    if len(anchor) < 8: return body
    b2 = re.sub(r"\s+", "", body)
    i = b2.find(anchor)
    if i < 0:
        anchor = anchor[-10:]
        i = b2.find(anchor) if len(anchor) >= 8 else -1
    if i < 0: return body
    want = i + len(anchor); cnt = 0
    for j, ch in enumerate(body):
        if not ch.isspace():
            if cnt == want: return body[j:]
            cnt += 1
    return ""

bad = []
for rid, items in byres.items():
    try: t = doc_text(items[0]["path"])
    except Exception: continue
    key = parse_key(t)
    if not key: continue
    for q in items:
        body = key.get(q["seq"])
        if not body: continue
        a, b = norm(q["stem"])[:28], norm(body)[:28]
        if not a: continue
        if difflib.SequenceMatcher(None, a, b).ratio() < 0.62: continue
        tail = tail_after_stem(body, q["stem"]).strip()
        # 粗判：切出来几乎没剩东西 = 原卷真没答案
        if len(re.sub(r"[\s　]", "", tail)) <= 6:
            bad.append((q["qid"], q["qtype"], "短", body[:160], tail[:60]))
        else:
            bad.append((q["qid"], q["qtype"], "长", body[:160], tail[:80]))

from collections import Counter
print("匹配上但取不到", len(bad), Counter(x[2] for x in bad).most_common())
print("\n--- 短样本(疑似原卷无答案) 10 条")
for x in [y for y in bad if y[2] == "短"][:10]:
    print(" #%s %s | body=%s" % (x[0], x[1], x[3].replace("\n", " ⏎ ")[:140]))
print("\n--- 长样本 12 条")
for x in [y for y in bad if y[2] == "长"][:12]:
    print(" #%s %s | body=%s" % (x[0], x[1], x[3].replace("\n", " ⏎ ")[:150]))
    print("      tail=%s" % x[4].replace("\n", " ⏎ "))
