"""1,447 待补答案里的 .doc 那 170 卷：Word 转 docx 后按题号 + 题干指纹双校验回填。
用法: python tools/refill_answers_doc.py [--apply] [--limit N]
"""
import sqlite3, re, os, sys, json, datetime, difflib, collections

ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)

DB = os.path.join(ROOT, "data", "app.db")
OUT = os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv")
APPLY = "--apply" in sys.argv
LIMIT = 0
if "--limit" in sys.argv:
    LIMIT = int(sys.argv[sys.argv.index("--limit") + 1])

import textkit
import docx

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
pend = [dict(r) for r in c.execute("""
    select q.id qid, q.resource_id rid, q.seq, q.stem, q.qtype, q.options, r.path, r.ext, r.name
    from questions q join resources r on q.resource_id=r.id
    where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''
      and r.ext='.doc'""")]
print("待补 %d 条 / %d 卷" % (len(pend), len(set(x["rid"] for x in pend))))
print("题型", collections.Counter(x["qtype"] for x in pend).most_common())

byres = {}
for x in pend:
    byres.setdefault(x["rid"], []).append(x)
if LIMIT:
    byres = dict(list(byres.items())[:LIMIT])


def norm(s):
    return re.sub(r"[\s\W_]+", "", s or "")


def doc_text(path):
    dx = textkit.convert_doc(path, os.path.join(ROOT, "data", "_doc_cache"))
    d = docx.Document(dx)
    out = [p.text for p in d.paragraphs]
    for tb in d.tables:
        for row in tb.rows:
            out.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(out)


SPLIT = re.compile(r"(?m)^\s*(\d{1,3})\s*[．.、]\s*")
ANS_L = re.compile(r"故选\s*[：:]?\s*([A-H])|答案\s*[：:]\s*([A-H])\b|^\s*([A-H])\s*$")
TAIL = re.compile(r"(?:故?选\s*[：:]?\s*([A-H])|答案\s*[：:]\s*([A-H]))\s*$")
KEY_RE = re.compile(r"参考答案|答案与解析|【答案】|答案：")


def parse_key(t):
    m = KEY_RE.search(t)
    if not m:
        return {}
    seg = t[m.start():]
    parts = SPLIT.split(seg)
    out = {}
    if len(parts) < 3:
        return out
    for i in range(1, len(parts) - 1, 2):
        try:
            no = int(parts[i])
        except Exception:
            continue
        out[no] = parts[i + 1].strip()[:1200]
    return out


filled, miss, nokey, sim_fail = [], [], 0, 0

# 公式图片在 .doc 里常只剩「＝」「＋」孤零零一串（如「因为a＋b＝M，ab≤2＝，所以＝2」），
# 这种答案写进库比留空更糟，一律拦下
BAD_FORMULA = re.compile(r"(?:[＝=＋+\-－×÷]\s*[，,。；;、）)]|[，,（(]\s*[＝=＋+]|[＝=]\s*[＝=]|≤\s*[，,])")


def ok_quality(ans):
    body = re.sub(r"\s+", "", ans or "")
    if re.fullmatch(r"[A-H]", body):
        return True
    if len(body) < 2:
        return False
    if BAD_FORMULA.search(ans):
        return False
    return True


def tail_after_stem(body, stem):
    """答案区会把题干重印一遍，答案在其后。按题干尾部锚点切出答案候选段。"""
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


STRIP_PRE = re.compile(r"^[\s　:：、.．]*(?:明确|解析|分析|解答|答案|答|解|点拨|点评)\s*[：:]?\s*")
BOILER = re.compile(r"^【(考点|分析|专题|点评|难度|点睛)】")


def pick_answer(body, stem, qtype):
    """从答案段的候选文本里抽答案；抽不到返回 None"""
    tail = tail_after_stem(body, stem)
    cand = tail or body
    cand = cand.strip()
    # 判断题优先：原卷正文常写「原题说法错误」「这种说法是正确的」，而「答案：」后面是空的
    if qtype == "judge":
        m = re.search(r"(?:原题|这种|此|该)?说法\s*(?:是)?\s*[（(]?\s*(正确|错误)", cand)
        if m:
            return m.group(1)
        if re.search(r"原题说法(正确|错误)|故(正确|错误)", cand):
            g = re.search(r"原题说法(正确|错误)|故(正确|错误)", cand)
            return next(x for x in g.groups() if x)
    if qtype == "choice":
        m = re.search(r"[（(]\s*([A-H])\s*[）)]", tail or "") or \
            re.search(r"故选\s*[：:]?\s*([A-H])|答案\s*[：:]\s*([A-H])", body)
        if m:
            g = next((x for x in m.groups() if x), None)
            if g:
                return g
        # 题干自身括号里就写着答案
        m = re.search(r"[（(]\s*([A-H])\s*[）)]", stem or "")
        if m:
            return m.group(1)
        return None
    # 非选择题
    m = re.search(r"【解答】\s*(?:解\s*[：:])?(.{4,600}?)(?:\s*【点睛】|\s*【点评】|\s*【分析】|$)", cand, re.S)
    if m:
        return ("解：" + m.group(1)).strip()
    t = STRIP_PRE.sub("", cand)
    t = BOILER.sub("", t).strip()
    if not t:
        # 只剩题干（原卷答案区就没写答案），回题干里找内联答案
        m = re.search(r"[（(]\s*([A-H])\s*[）)]", stem or "")
        if m and qtype in ("choice", "solve"):
            return m.group(1)
        return None
    if t == cand.strip():  # 没剥掉任何前缀，说明不是答案开头
        return None
    # 「答案：．」这种空的说明原卷答案是图片，别把整段解析当答案
    t = re.split(r"\n\s*答案\s*[：:]\s*[．.。；;、]?\s*$", t)[0].strip()
    t = re.split(r"\n\s*\n", t)[0].strip()
    t = re.sub(r"\s*答案\s*[：:]\s*[．.。；;、]?\s*$", "", t).strip()
    # 剥掉开头的题号与分值（parse_key 切漏时答案段会带上）
    t = re.sub(r"^\d{1,3}\s*[．.、]\s*(?:[（(]\s*\d+\s*分\s*[）)])?\s*", "", t).strip()
    if len(t) < 2:
        return None
    return t[:600]


for rid, items in byres.items():
    path = items[0]["path"]
    if not os.path.exists(path):
        nokey += 1
        continue
    try:
        t = doc_text(path)
    except Exception as e:
        print("  转换失败 #%d %s" % (rid, str(e)[:50]))
        nokey += 1
        continue
    key = parse_key(t)
    if not key:
        nokey += 1
        continue
    for q in items:
        body = key.get(q["seq"])
        if not body:
            miss.append((q["qid"], q["qtype"], "无此题号"))
            continue
        a, b = norm(q["stem"])[:28], norm(body)[:28]
        if not a:
            continue
        sim = difflib.SequenceMatcher(None, a, b).ratio()
        if sim < 0.62:
            sim_fail += 1
            continue
        ans = pick_answer(body, q["stem"], q["qtype"])
        if ans and ok_quality(ans):
            filled.append((q["qid"], rid, q["seq"], q["qtype"], ans, sim))
        elif ans:
            miss.append((q["qid"], q["qtype"], "答案公式残缺"))
        else:
            miss.append((q["qid"], q["qtype"], "取不到答案"))

print("取到答案 %d 条（选择 %d / 非选择 %d）"
      % (len(filled), sum(1 for f in filled if f[3] == "choice"), sum(1 for f in filled if f[3] != "choice")))
print("匹配上但取不到 %d 条；指纹不符 %d；卷无答案段 %d" % (len(miss), sim_fail, nokey))
for f in filled[:8]:
    print("  #%-8s seq=%-3s %-6s sim=%.2f | %s" % (f[0], f[2], f[3], f[5], f[4][:50].replace("\n", " ")))

if not APPLY:
    print("\n[dry-run] 加 --apply 写入")
    sys.exit()

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for qid, rid, seq, qt, ans, sim in filled:
    c.execute("update questions set answer=?, has_answer=1, cond_reason=NULL where id=?", (ans, qid))
    log.append([qid, "回原卷补答案(doc,sim=%.2f)" % sim, "", ans, 0, ts])
c.commit()
with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
    __import__("csv").writer(f).writerows(log)
print("已补 %d 条 -> %s" % (len(log), OUT))
