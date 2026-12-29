# -*- coding: utf-8 -*-
"""池外可修复档 dry 复核（只读）：
  CLOSE 断头 IMG token 落地可补闭合；EMBED 题干嵌答案可剥回；MIXED 解析前段可清尾。
  输出各档可修/不可修计数 + 样本，不写库。
"""
import sqlite3, csv, os, re, json, glob, collections

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)

HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
EXT = re.compile(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp)$", re.I)
EMBED = re.compile(r"[=＝]\s*[-−]?\d|[＝=]\s*[A-D]|是\s*[-−]?\d|为\s*[-−]?\d")
TM = re.compile(r"题型\s*[一二三四五六七八九十]+")

u = list(csv.DictReader(open(sorted(glob.glob(os.path.join(EXP, "outside_unsalvage_*.csv")))[-1], encoding="utf-8-sig")))
by = collections.defaultdict(list)
for r in u: by[r["bucket"]].append(r)

def load(qid):
    d = con.execute("""SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"qtype": d[0], "stem": d[1] or "", "options": d[2] or "", "answer": d[3] or "",
            "analysis": d[4] or "", "images": d[5] or "", "ha": d[6]}

# ---- CLOSE ----
print("== F_CLOSE 断头补闭合 ==")
close_ok, close_bad, close_sample = 0, 0, []
for r in by["F_CLOSE"]:
    q = load(r["qid"])
    if not q: continue
    rid = r["rid"]
    ok_tok = bad_tok = 0
    for f in ("stem", "options", "answer", "analysis"):
        v = q[f]
        if not isinstance(v, str) or "【IMG:" not in v: continue
        for m in HEAD_OPEN.finditer(v):
            tok = m.group(1)
            if EXT.search(tok) and os.path.exists(os.path.join(MEDIA, str(rid), tok)):
                ok_tok += 1
            else:
                bad_tok += 1
    if ok_tok > 0 and bad_tok == 0:
        close_ok += 1
        if len(close_sample) < 5: close_sample.append((r["qid"], ok_tok, bad_tok))
    else:
        close_bad += 1
print("  可补闭合(断头全落地)", close_ok, " 不可补(有未落地/截断token)", close_bad)
for s in close_sample: print("   样本", s)

# ---- EMBED ----
print("\n== K_EMBED 嵌答案剥回 ==")
emb_ok, emb_bad, emb_sample = 0, 0, []
for r in by["K_EMBED"]:
    q = load(r["qid"])
    if not q: continue
    has_ans = q["ha"] == 1 or q["answer"].strip()
    if EMBED.search(q["stem"]) and has_ans:
        emb_ok += 1
        if len(emb_sample) < 6: emb_sample.append((r["qid"], q["stem"][:60], q["answer"][:20]))
    else:
        emb_bad += 1
print("  可剥回(嵌值且answer已有)", emb_ok, " 不可剥回", emb_bad)
for s in emb_sample: print("   样本", s)

# ---- MIXED ----
am = by.get("F_MIXED", [])
print("\n== F_MIXED 清尾 ==", len(am))

# ---- 其余档计数 ----
print("\n== 不属自动修复档 ==")
for b in ["K_LONG", "K_SCRIPT", "K_MAT", "K_OPEN", "K_OTHER", "I_REF",
          "D_EMPTY", "D_IMG_BARE", "D_PLACEHOLDER", "D_RELIC"]:
    print("  ", b, len(by.get(b, [])))
con.close()
