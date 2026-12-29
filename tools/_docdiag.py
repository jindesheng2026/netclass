"""诊断 refill_answers_doc 里「匹配上但取不到」的答案段实际长什么样"""
import sqlite3, re, os, sys, difflib, random
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import textkit, docx

DB = os.path.join(ROOT, "data", "app.db")
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
pend = [dict(r) for r in c.execute("""
    select q.id qid, q.resource_id rid, q.seq, q.stem, q.qtype, r.path
    from questions q join resources r on q.resource_id=r.id
    where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''
      and r.ext='.doc'""")]
print("待补", len(pend))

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
random.seed(7)
rids = random.sample(list(byres), min(6, len(byres)))
shown = 0
for rid in rids:
    items = byres[rid]
    try: t = doc_text(items[0]["path"])
    except Exception as e:
        print("转换失败", rid, e); continue
    key = parse_key(t)
    print("\n===== #%s %s  待补%d 答案段题号%d" % (rid, items[0]["path"].split("\\")[-1][:30], len(items), len(key)))
    for q in items:
        body = key.get(q["seq"])
        if not body: continue
        a, b = norm(q["stem"])[:28], norm(body)[:28]
        if not a: continue
        if difflib.SequenceMatcher(None, a, b).ratio() < 0.62: continue
        print("  -- seq=%s %s  题干指纹=%s" % (q["seq"], q["qtype"], a[:20]))
        print("     body全文(%d字): %s" % (len(body), body[:300].replace("\n", " ⏎ ")))
        shown += 1
        if shown >= 14: break
    if shown >= 14: break
