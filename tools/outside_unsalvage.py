# -*- coding: utf-8 -*-
"""池外命中集可挽救性分层（dry，只读不写库）。

DEL 不可挽救（规则救不回、无留档价值）：
  D_RELIC 题干整段解析/答案起头
  D_EMPTY 题干残片（空/极短且无设问位）
  D_PILE  选择题选项残缺(<2)且无落地图
  D_PLACEHOLDER 无答案+无解析+无图 纯占位残题
  D_IMG_BARE 说图无标记且无答案无解析（纯缺图残题）
FIX 可修：F_CLOSE 断头token落地可闭合 / F_MIXED 解析前段完整可清尾
留档：K_SCRIPT 上标编号误报 / K_LONG 长材料 / K_MAT 材料合并 / K_EMBED 嵌答案误报 / K_OPEN 悬空有图有答
挂标：I_REF 说图无标记但有落地图或有答有解析
"""
import sqlite3, csv, os, re, json, glob, collections, datetime

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)

src = sorted(glob.glob(os.path.join(EXP, "outside_bucket_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))

HEAD_PARSE = re.compile(r"^\s*(答案|解析|∵|∴|故选|【答案】|【解析】)")
ASK = re.compile(r"证|求|计算|化简|解方程|判断|说明|比较|多少|几|什么|怎样|如何|请|把|将|画|填|选|找|数|图|式|值|倍|积|角|边|数")
IMG_RE = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")

def load(qid):
    d = con.execute("""SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"qtype": d[0], "stem": d[1] or "", "options": d[2] or "", "answer": d[3] or "",
            "analysis": d[4] or "", "images": d[5] or "", "ha": d[6]}

def flat(s): return re.sub(r"[\s\u3000]", "", s or "")

def landed(rid, imgs):
    try: arr = json.loads(imgs or "[]")
    except Exception: arr = []
    n = 0
    for x in arr:
        if os.path.exists(os.path.join(MEDIA, str(rid), str(x))): n += 1
    return n

def opt_len(opts):
    try:
        a = json.loads(opts or "[]")
        return len(a) if isinstance(a, list) else 0
    except Exception: return 0

def classify(r):
    q = load(r["qid"])
    if q is None: return "GONE", "缺失"
    st, op, an, al, im = q["stem"], q["options"], q["answer"], q["analysis"], q["images"]
    no_ans = not an.strip(); no_anl = not al.strip(); no_img = im in ("", "[]")
    nopt = opt_len(op); nland = landed(r["rid"], im)
    f = r["flag"]; sev = r["sev"]; fs = flat(st)

    if HEAD_PARSE.search(st): return "D_RELIC", "整段解析/答案起头"
    if not fs or (len(fs) < 8 and not ASK.search(fs) and nland == 0):
        return "D_EMPTY", "题干残片"
    if q["qtype"] == "choice" and nopt < 2 and nland == 0:
        return "D_PILE", "选项残缺无图"
    if f == "img_ref_absent" and no_ans and no_anl:
        return "D_IMG_BARE", "缺图无答案无解析"
    if no_ans and no_anl and no_img and len(fs) < 30:
        return "D_PLACEHOLDER", "无答无解析无图占位"
    # 可修
    if f == "img_head" and nland > 0:
        return "F_CLOSE", "断头token落地可闭合"
    if f == "analysis_mixed" and len(flat(al)) >= 15:
        return "F_MIXED", "解析前段完整可清尾"
    # 挂标
    if f == "img_ref_absent":
        return "I_REF", "说图漏标(有图/有答)"
    # 留档
    if f == "missing_script": return "K_SCRIPT", "上标/编号误报留档"
    if f == "stem_long": return "K_LONG", "长材料warn"
    if f == "stem_next_q": return "K_MAT", "材料合并/缺答案完整题留档"
    if f == "stem_has_ans": return "K_EMBED", "嵌答案/误报留档"
    if f == "stem_tail_open": return "K_OPEN", "悬空有图/有答留档"
    return "K_OTHER", "其他留档"

bucket, stat, detail = {}, collections.Counter(), collections.Counter()
for r in rows:
    b, why = classify(r)
    bucket[r["qid"]] = (b, why, r)
    stat[b] += 1; detail[(b, r["flag"])] += 1

print("命中去重", len(bucket))
order = ["D_RELIC", "D_EMPTY", "D_PILE", "D_IMG_BARE", "D_PLACEHOLDER", "F_CLOSE", "F_MIXED", "I_REF", "K_SCRIPT", "K_LONG", "K_MAT", "K_EMBED", "K_OPEN", "K_OTHER", "GONE"]
for b in order:
    if stat[b]: print("  %-14s %6d" % (b, stat[b]))
print("\n明细:")
for (b, f), n in sorted(detail.items()):
    print("  %-14s %-18s %6d" % (b, f, n))

deln = sum(stat[b] for b in ("D_RELIC", "D_EMPTY", "D_PILE", "D_IMG_BARE", "D_PLACEHOLDER"))
print("\n不可挽救删除候选", deln)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out = os.path.join(EXP, f"outside_unsalvage_{stamp}.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "why", "flag", "sev", "stem", "answer", "analysis", "images"])
    for qid, (b, why, r) in sorted(bucket.items(), key=lambda x: (x[1][0], int(x[0]))):
        q = load(qid)
        w.writerow([qid, r["rid"], r["qtype"], r["has_answer"], b, why, r["flag"], r["sev"],
                    (q["stem"] or "")[:200], (q["answer"] or "")[:80], (q["analysis"] or "")[:120], q["images"]])
print("清单", out, len(bucket))
con.close()
