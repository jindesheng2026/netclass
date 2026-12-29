# -*- coding: utf-8 -*-
"""留档 4,371 抢救 dry：复跑 check_q，分 RESCUE(可保留修复) / DEL(抢救失败)。
不写库。导出 rescue/del 两张 CSV + 交叉分布。"""
import sqlite3, csv, os, re, sys, glob, json, collections, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, "data", "app.db"); EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

cs = [x for x in glob.glob(os.path.join(EXP, "outside_keep_20*.csv")) if "final" not in x and "bak" not in x]
rows = list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
print("留档清单", len(rows))

BLOCK = {"empty_stem","relic_stem","ans_is_stem","fffd","mix_opt","opt_bad","img_missing",
         "bare_stem","stem_tail_title","anl_swallow","ans_leak","stem_has_ans","stem_garbled"}
# stem_next_q：多小问综合题误报，整档剔出删除集（前序护栏口径），仅记录
NEXTQ = "stem_next_q"

def load(qid, rid):
    d = con.execute("""SELECT qtype,stem,options,answer,analysis,images,coalesce(has_answer,0)
        FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    return {"qtype": d[0], "stem": d[1] or "", "options": d[2] or "", "answer": d[3] or "",
            "analysis": d[4] or "", "images": d[5] or "", "ha": d[6], "_subject": smap.get(rid, "")}

rescue, dele = [], []
cross = collections.Counter(); flag_stat = collections.Counter()
for r in rows:
    q = load(r["qid"], r["rid"])
    if not q: continue
    qd = {"id": int(r["qid"]), "resource_id": int(r["rid"]), "seq": 0, "qtype": q["qtype"],
          "stem": q["stem"], "options": q["options"], "answer": q["answer"], "analysis": q["analysis"],
          "images": q["images"], "has_answer": q["ha"], "pickable": 0, "_subject": q["_subject"]}
    try:
        flags = qa.check_q(qd)
    except Exception as e:
        flags = [("scan_error", 1, str(e)[:40])]
    blocks = [f for f, s, _ in flags if f in BLOCK]
    for f, s, _ in flags: flag_stat[f] += 1
    nextq = NEXTQ in [f for f, _, _ in flags]
    no_ans = not q["answer"].strip(); no_anl = not q["analysis"].strip()
    # 抢救判定：无真 block、有答案、有解析 → RESCUE；否则按原因细分 DEL
    if not blocks and not no_ans and not no_anl:
        rescue.append((r, q, flags, "可保留"))
        cross[(r["kind"], "RESCUE")] += 1
    else:
        if blocks:
            reason = "block:" + "/".join(sorted(set(blocks))) + ("；next_q误报" if nextq else "")
            tag = "DEL_FRAG"
        elif no_ans:
            reason = "题干完整缺答案" + ("；next_q误报" if nextq else "")
            tag = "DEL_NOANS"
        else:
            reason = "有答案缺解析" + ("；next_q误报" if nextq else "")
            tag = "DEL_NOANL"
        dele.append((r, q, flags, tag + " | " + reason))
        cross[(r["kind"], tag)] += 1

print("\nRESCUE 可保留", len(rescue), " DEL 抢救失败", len(dele))
print("\n交叉分布（原档 × 处置）:")
for k, n in sorted(cross.items()): print("  ", k, n)
print("\nflag 命中统计:")
for f, n in flag_stat.most_common(): print("  ", f, n)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
def dump(name, items):
    out = os.path.join(EXP, f"outside_keep_{name}_{stamp}.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid","rid","qtype","has_answer","kind","reason","flags","stem","answer","analysis","images"])
        for r, q, flags, reason in items:
            w.writerow([r["qid"], r["rid"], q["qtype"], q["ha"], r["kind"], reason,
                        "|".join(f for f,_,_ in flags), q["stem"][:200], q["answer"][:80], q["analysis"][:120], q["images"]])
    print(name, out, len(items))
dump("rescue", rescue); dump("del", dele)
con.close()
