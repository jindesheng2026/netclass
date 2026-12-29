# -*- coding: utf-8 -*-
"""修复 dry v2：
CLOSE 断头 token 截断扩展名 → 用 images 数组完整名前缀补全 + 落地验证。
EMBED 嵌答案剥回：放宽等值/负号匹配；区分可剥回(解析完整)与题干残缺真坏。
只读。
"""
import sqlite3, csv, os, re, json, glob, collections

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
EMBED = re.compile(r"[=＝＝]\s*[-−﹣]?\d|[＝=]\s*[A-D]|是\s*[-−﹣]?\d|为\s*[-−﹣]?\d")

u = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_unsalvage_*.csv")))[-1], encoding="utf-8-sig")))
by = collections.defaultdict(list)
for r in u: by[r["bucket"]].append(r)

def load(qid):
    d = con.execute("""SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"qtype": d[0], "stem": d[1] or "", "options": d[2] or "", "answer": d[3] or "",
            "analysis": d[4] or "", "images": d[5] or "", "ha": d[6]}

def img_index(rid, imgs):
    try: arr = json.loads(imgs or "[]")
    except Exception: arr = []
    out = []
    for x in arr:
        x = str(x)
        out.append((x, os.path.exists(os.path.join(MEDIA, str(rid), x))))
    return out

def match_full(tok, idx):
    """截断 token 在前缀匹配 images 完整名且落地；返回完整名或 None。"""
    cand = [full for full, ok in idx if ok and (full.startswith(tok) or tok.startswith(full))]
    if len(cand) == 1: return cand[0]
    # 去扩展名再比 base
    def base(s): return re.sub(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp)$", "", s, flags=re.I)
    bt = base(tok)
    cand = [full for full, ok in idx if ok and base(full) == bt]
    return cand[0] if len(cand) == 1 else None

# ---- CLOSE v2 ----
print("== F_CLOSE 截断补全 v2 ==")
ok, bad, sample = 0, 0, []
bad_detail = collections.Counter()
for r in by["F_CLOSE"]:
    q = load(r["qid"])
    if not q: continue
    idx = img_index(r["rid"], q["images"])
    all_ok, any_tok = True, False
    for f in ("stem", "options", "answer", "analysis"):
        v = q[f]
        if not isinstance(v, str) or "【IMG:" not in v: continue
        for m in HEAD_OPEN.finditer(v):
            any_tok = True
            if not match_full(m.group(1), idx): all_ok = False
    if any_tok and all_ok:
        ok += 1
        if len(sample) < 5: sample.append(r["qid"])
    else:
        bad += 1
        if not idx: bad_detail["images空"] += 1
        elif not any_tok: bad_detail["无断头"] += 1
        else: bad_detail["匹配不上/未落地"] += 1
print("  可补全", ok, " 不可补", bad, " 不可补细分", dict(bad_detail))
for s in sample: print("   样本", s)

# ---- EMBED v2 ----
print("\n== K_EMBED 剥回 v2 ==")
emb_ok, emb_bad, e_sample, b_sample = 0, 0, [], []
for r in by["K_EMBED"]:
    q = load(r["qid"])
    if not q: continue
    has_ans = q["ha"] == 1 or q["answer"].strip()
    anl_ok = len(q["analysis"].strip()) >= 15
    fs = re.sub(r"[\s\u3000]", "", q["stem"])
    if EMBED.search(q["stem"]) and has_ans and anl_ok and len(fs) >= 12:
        emb_ok += 1
        if len(e_sample) < 6: e_sample.append((r["qid"], q["stem"][:55], q["answer"][:18]))
    else:
        emb_bad += 1
        if len(b_sample) < 6: b_sample.append((r["qid"], "anl%d" % len(q["analysis"]), q["stem"][:45]))
print("  可剥回(嵌值+有答+解析完整+题干够长)", emb_ok, " 不可剥回(残题)", emb_bad)
for s in e_sample: print("   可修", s)
for s in b_sample: print("   残题", s)
con.close()
