"""①类剩余 1194 条里「答案区=题干重印+空位已填」这一型：用字符级 diff 把填入值抽成答案。
这类原文长得像：题干重印，原空位（　　）/____ 处填了字，全卷没有【解答】段。
用法: python tools/refill_answers_inline.py [--apply]
"""
import sqlite3, os, re, sys, difflib, collections, datetime, csv
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
import textkit

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("""select q.id qid, q.resource_id rid, q.seq, q.qtype, q.stem, r.ext, r.path, r.name
   from questions q join resources r on q.resource_id=r.id
   where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''""").fetchall()
print("剩余待补 %d" % len(rows))

SPLIT = re.compile(r"(?m)^\s*(\d{1,3})\s*[．.、]\s*")
KEY = re.compile(r"参考答案|答案与解析|【答案】")
texts = {}


def flat(s):
    return re.sub(r"[\s\u3000]+", "", s or "")


def get_text(rid, ext, path):
    if rid in texts:
        return texts[rid]
    t = ""
    try:
        if ext == ".pdf":
            lines, _ = textkit.extract_pdf(path)
        elif ext == ".doc":
            lines, _ = textkit.extract_doc(path, cache_dir=os.path.join(ROOT, "data", "_doc_cache"))
        else:
            lines, _ = textkit.extract_docx(path)
        t = "\n".join(x if isinstance(x, str) else str(x) for x in lines)
    except Exception:
        pass
    texts[rid] = t
    return t


def keymap(t):
    m = KEY.search(t)
    if not m:
        return {}
    seg = t[m.start():]
    parts = SPLIT.split(seg)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        try:
            out[int(parts[i])] = parts[i + 1]
        except Exception:
            pass
    return out


SENT = re.compile(r"[^。；;\n！？!?]+[。；;\n！？!?]?")


def extract_inline(stem, body):
    ns, nb = flat(stem), flat(body)
    if not ns or not nb:
        return None, 0
    if difflib.SequenceMatcher(None, ns, nb).ratio() < 0.80:
        return None, 0
    # 在原 body 上做 diff（保留标点便于切句）
    sm = difflib.SequenceMatcher(None, flat(stem), flat(body))
    cuts = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("insert", "replace") and j2 > j1:
            frag = nb[j1:j2].strip()
            if frag and re.search(r"[0-9A-Za-z\u4e00-\u9fa5]", frag):
                cuts.append((j1, j2, frag))
    if not cuts:
        return None, 0
    # 用填入值在原 body（去空白版）里的位置，反推原 body 中的句子
    kept = []
    for j1, j2, frag in cuts:
        # 在原始 body 中找该 fragment 的近似位置：按去空白计数
        idx = j2
        cnt = 0
        for k, ch in enumerate(body):
            if not ch.isspace():
                cnt += 1
                if cnt >= idx:
                    idx = k
                    break
        seg_start = max(0, idx - 90)
        piece = body[seg_start:idx + 40]
        for s in SENT.findall(piece):
            if frag in flat(s) and s.strip():
                kept.append(s.strip())
                break
    if not kept:
        # 退化：直接把填入值串成一句
        txt = "；".join(x[2] for x in cuts)
        return (txt[:300], len(cuts)) if len(txt) >= 2 else (None, 0)
    seen, out = set(), []
    for s in kept:
        k = flat(s)
        if k and k not in seen:
            seen.add(k); out.append(s)
    txt = "".join(out)[:600]
    return (txt, len(cuts)) if len(flat(txt)) >= 2 else (None, 0)


def ok(ans):
    """答案里塞满图片标记、或英文数字乱序（页脚/页码混入）的不要"""
    if not ans:
        return False
    img = sum(len(m) for m in re.findall(r"【IMG:[^】]*】", ans))
    if img and img / max(len(ans), 1) > 0.25:
        return False
    body = re.sub(r"【IMG:[^】]*】", "", ans)
    if len(flat(body)) < 2:
        return False
    if re.search(r"\d+\.[A-Za-z]", body) and len(re.findall(r"[A-Za-z]{3,}", body)) >= 4:
        return False
    return True


got, lowsim = [], 0
for r in rows:
    t = get_text(r["rid"], r["ext"], r["path"])
    if not t:
        continue
    km = keymap(t)
    body = km.get(r["seq"])
    if not body:
        continue
    ans, nc = extract_inline(r["stem"], body)
    if ans and ok(ans):
        got.append((r, ans, nc))
    else:
        lowsim += 1

print("重印内联型可补 %d 条；sim 不够或抽不出 %d" % (len(got), lowsim))
print("题型", collections.Counter(x[0]["qtype"] for x in got).most_common())
for r, ans, nc in got[:10]:
    print("\n#%s seq=%s %s 填入点%d" % (r["qid"], r["seq"], r["ext"], nc))
    print("  答案: %s" % ans.replace("\n", "⏎")[:160])

if not APPLY:
    print("\n[dry-run] 加 --apply 写入")
    sys.exit()

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for r, ans, nc in got:
    c.execute("update questions set answer=?, has_answer=1, cond_reason=NULL where id=?", (ans, r["qid"]))
    log.append([r["qid"], "回原卷补答案(重印内联,%d处)" % nc, "", ans[:200], 0, ts])
c.commit()
with open(os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv"), "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("已补 %d 条" % len(log))
