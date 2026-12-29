# -*- coding: utf-8 -*-
"""池外 4,473 最终三分类 dry：R_FIX 可自动修复 / DEL 真坏待删 / KEEP 留档。
不写库。导出三张清单 + 汇总。
"""
import sqlite3, csv, os, re, json, glob, collections, datetime

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
EMBED = re.compile(r"[=＝]\s*[-−﹣]?\d|[＝=]\s*[A-D]|是\s*[-−﹣]?\d|为\s*[-−﹣]?\d")
ASK = re.compile(r"证|求|计算|化简|解方程|判断|说明|比较|多少|几|什么|怎样|如何|请|把|将|画|填|选|找|数|式|值|倍|积|角|边|函数|不等式|因式")

u = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_unsalvage_*.csv")))[-1], encoding="utf-8-sig")))

def load(qid):
    d = con.execute("""SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"qtype": d[0], "stem": d[1] or "", "options": d[2] or "", "answer": d[3] or "",
            "analysis": d[4] or "", "images": d[5] or "", "ha": d[6]}

def idx_land(rid, imgs):
    try: arr = json.loads(imgs or "[]")
    except Exception: return [], 0
    out = [(str(x), os.path.exists(os.path.join(MEDIA, str(rid), str(x)))) for x in arr]
    return out, sum(1 for _, ok in out if ok)

def match_full(tok, idx):
    # 截断的是扩展名，文件名主体须完整；短前缀(单字母/rid)不算可修
    def base(s): return re.sub(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp).*$", "", s, flags=re.I)
    bt = base(tok)
    if len(bt) < 8: return None
    cand = [f for f, ok in idx if ok and f.startswith(tok)
            and len(base(f)) - len(bt) <= 1]
    return cand[0] if len(cand) == 1 else None

FIX, DEL, KEEP = [], [], []
stat = collections.Counter()

for r in u:
    q = load(r["qid"])
    if not q: continue
    b = r["bucket"]; rid = r["rid"]
    idx, nland = idx_land(rid, q["images"])
    fs = re.sub(r"[\s\u3000]", "", q["stem"])
    no_ans = not q["answer"].strip(); no_anl = not q["analysis"].strip()
    has_ans = q["ha"] == 1 or q["answer"].strip()

    # ---- D 档（前序收紧口径）----
    if b in ("D_EMPTY", "D_IMG_BARE", "D_PLACEHOLDER", "D_RELIC"):
        # 收紧：有答案字段的 RELIC 留人工；有选项/设问的 PLACEHOLDER 待补
        if b == "D_RELIC" and has_ans:
            KEEP.append((r, "RELIC有答案→人工")); stat["KEEP_relic_ans"] += 1; continue
        if b == "D_PLACEHOLDER":
            nopt = 0
            try: nopt = len(json.loads(q["options"] or "[]"))
            except Exception: pass
            if nopt >= 2 or ASK.search(q["stem"]):
                KEEP.append((r, "有选项/设问缺答案→待补")); stat["KEEP_need_ans"] += 1; continue
        DEL.append((r, "DEL_" + b)); stat["DEL_" + b] += 1; continue

    # ---- EMBED ----
    if b == "K_EMBED":
        ans = re.sub(r"[\s．.。;；,，()（）]", "", q["answer"])
        fs_clean = re.sub(r"[\s．.。;；,，()（）]", "", q["stem"])
        tail_ok = len(ans) >= 2 and ans in fs_clean
        anl_ok = len(q["analysis"].strip()) >= 15
        broken = ("()/()" in q["stem"] or "（）/（）" in q["stem"]
                  or re.search(r"函数\s+(的值域|的减区间|的单调)", q["stem"])
                  or "解析 画树" in q["stem"] or q["analysis"].strip().startswith("，")
                  or re.search(r"\n\d", q["stem"]))
        ans_placeholder = bool(re.match(r"^图\s*\d", q["answer"].strip()))
        if ans_placeholder:
            KEEP.append((r, "答案填图号→人工")); stat["KEEP_EMBED_BORDER"] += 1
        elif tail_ok and has_ans and anl_ok and len(fs) >= 12 and ASK.search(q["stem"]) and not broken:
            FIX.append((r, "FIX_EMBED")); stat["FIX_EMBED"] += 1
        elif anl_ok and len(fs) >= 8 and not broken:
            KEEP.append((r, "嵌答案边界→人工")); stat["KEEP_EMBED_BORDER"] += 1
        else:
            DEL.append((r, "DEL_EMBED_BARE")); stat["DEL_EMBED_BARE"] += 1
        continue

    # ---- CLOSE 不可补档细分 ----
    if b == "F_CLOSE":
        toks = [m.group(1) for f in ("stem", "options", "answer", "analysis") for m in HEAD_OPEN.finditer(q[f])]
        can_fix = toks and all(match_full(t, idx) for t in toks)
        if can_fix:
            FIX.append((r, "FIX_CLOSE")); stat["FIX_CLOSE"] += 1
        elif no_ans and no_anl and nland == 0:
            DEL.append((r, "DEL_CLOSE_BARE")); stat["DEL_CLOSE_BARE"] += 1
        elif len(fs) < 8 and not ASK.search(fs):
            DEL.append((r, "DEL_CLOSE_SHORT")); stat["DEL_CLOSE_SHORT"] += 1
        else:
            KEEP.append((r, "CLOSE标记瑕疵/有答案留档")); stat["KEEP_CLOSE"] += 1
        continue

    # ---- 其余留档 ----
    KEEP.append((r, "KEEP_" + b)); stat["KEEP_" + b] += 1

print("可修复", len(FIX), " 真坏待删", len(DEL), " 留档", len(KEEP))
print("\n修复档:", {k: v for k, v in stat.items() if k.startswith("FIX")})
print("\n删除档:", {k: v for k, v in stat.items() if k.startswith("DEL")})
print("\n留档档:", {k: v for k, v in stat.items() if k.startswith("KEEP")})

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
def dump(name, rows, extra):
    out = os.path.join(EXP, f"outside_{name}_{stamp}.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid", "rid", "qtype", "has_answer", "kind", "flag", "stem", "answer", "analysis", "images"])
        for r, kind in rows:
            q = load(r["qid"])
            w.writerow([r["qid"], r["rid"], r["qtype"], r["has_answer"], kind, r["flag"],
                        (q["stem"] or "")[:200], (q["answer"] or "")[:80], (q["analysis"] or "")[:120], q["images"]])
    print(name, out, len(rows))

dump("fix", FIX, None)
dump("del", DEL, None)
dump("keep", KEEP, None)
con.close()
