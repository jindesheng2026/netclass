# -*- coding: utf-8 -*-
"""留档 4,371 最终分档 dry：真坏删除集 del901 / 留档 keep。
真坏判定（无 block 例外）：
  - 命中真 block flag；或
  - 无答案 且 无解析；或
  - 无设问词且 flat<25（材料罗列）；或 flat<8（残片）
留档：RESCUE 完整 + 缺答案有解析 + 缺解析有答案。不写库。
"""
import sqlite3, csv, os, re, sys, glob, collections, datetime, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, "data", "app.db"); EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

BLOCK = {"empty_stem","relic_stem","ans_is_stem","fffd","mix_opt","opt_bad","img_missing",
         "bare_stem","stem_tail_title","anl_swallow","ans_leak","stem_has_ans","stem_garbled"}
ASK = re.compile(r"证|求|计算|化简|解方程|判断|说明|比较|多少|几|什么|怎样|如何|请|把|将|画|填|选|找|函数|不等式|因式|证明|分解|列式|运算|各式|下列|正确|错误|不正确")
def flat(s): return re.sub(r"[\s　]", "", s or "")

cs = [x for x in glob.glob(os.path.join(EXP, "outside_keep_20*.csv")) if "final" not in x and "bak" not in x]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))

# 豁免：嵌答案可剥回 / 题干完整仅答案占位，剔出删除集留档
EXEMPT = {"1203066", "1202862", "1048129"}

def load(qid, rid):
    d = con.execute("""SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"qtype": d[0], "stem": d[1] or "", "options": d[2] or "", "answer": d[3] or "",
            "analysis": d[4] or "", "images": d[5] or "", "ha": d[6], "_subject": smap.get(rid, "")}

dels, keeps = [], []
reason_stat = collections.Counter()
for r in rows:
    q = load(r["qid"], r["rid"])
    if not q: continue
    if r["qid"] in EXEMPT:
        keeps.append((r, q, "豁免留档", "")); reason_stat["豁免留档"] += 1; continue
    qd = {"id": int(r["qid"]), "resource_id": int(r["rid"]), "seq": 0, "qtype": q["qtype"],
          "stem": q["stem"], "options": q["options"], "answer": q["answer"], "analysis": q["analysis"],
          "images": q["images"], "has_answer": q["ha"], "pickable": 0, "_subject": q["_subject"]}
    try: flags = qa.check_q(qd)
    except Exception as e: flags = [("scan_error", 1, str(e)[:40])]
    blocks = [f for f, _, _ in flags if f in BLOCK]
    f = flat(q["stem"]); noans = not q["answer"].strip(); noanl = not q["analysis"].strip()
    has_ask = bool(ASK.search(q["stem"]))
    try: nopt = len(json.loads(q["options"] or "[]"))
    except Exception: nopt = 0
    choice_ok = q["qtype"] in ("choice", "multi") and nopt >= 2
    if blocks:
        reason = "block:" + "/".join(sorted(set(blocks)))
        dels.append((r, q, reason, "|".join(f for f,_,_ in flags)))
    elif noans and noanl:
        reason = "缺答案缺解析"
        dels.append((r, q, reason, "|".join(f for f,_,_ in flags)))
    elif not choice_ok and ((not has_ask and len(f) < 25) or len(f) < 8):
        reason = "材料罗列/残片"
        dels.append((r, q, reason, "|".join(f for f,_,_ in flags)))
    else:
        reason = "RESCUE完整" if (not noans and not noanl) else ("缺答案有解析" if noans else "缺解析有答案")
        keeps.append((r, q, reason, "|".join(f for f,_,_ in flags)))
    reason_stat[reason] += 1

print("删除集", len(dels), " 留档", len(keeps))
for k, n in reason_stat.most_common(): print("  ", k, n)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
def dump(name, items):
    out = os.path.join(EXP, f"outside_keep_{name}_{stamp}.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid","rid","qtype","has_answer","kind","reason","flags","stem","answer","analysis","images"])
        for r, q, reason, fl in items:
            w.writerow([r["qid"], r["rid"], q["qtype"], q["ha"], r["kind"], reason, fl,
                        q["stem"][:200], q["answer"][:80], q["analysis"][:120], q["images"]])
    print(name, out, len(items))
dump("del901", dels); dump("keep", keeps)
con.close()
