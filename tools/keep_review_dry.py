# -*- coding: utf-8 -*-
"""保留集 135,775 复判 dry（单进程）。
分层：clean 无 flag / sev1 block 待删候选 / sev2 warn / sev0 标记。
预判可修复动作：img_close 补闭合、strip_ans 剥嵌答案、mixed_tail 清尾。不写库。"""
import sqlite3, csv, os, re, sys, glob, collections, datetime, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, "data", "app.db"); EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

BLOCK = {"empty_stem","relic_stem","ans_is_stem","fffd","mix_opt","opt_bad","img_missing",
         "bare_stem","stem_tail_title","anl_swallow","ans_leak","stem_has_ans","stem_garbled"}
CLOSED = re.compile(r"【IMG:[^】]+】")
OPEN = re.compile(r"【IMG:([^\s】】]+)")
EXT = re.compile(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp)$", re.I)
TM = re.compile(r"题型\s*[一二三四五六七八九十]+")

kf = sorted(glob.glob(os.path.join(EXP, "outside_majority_keep_20*.csv")))[-1]
rows = list(csv.DictReader(open(kf, encoding="utf-8-sig")))
print("保留集", len(rows))

stat = collections.Counter(); code_freq = collections.Counter()
act = collections.Counter()
block_rows, fix_rows, clean_rows = [], [], []
n = 0
for r in rows:
    qid = r["qid"]
    d = con.execute("""SELECT resource_id,seq,qtype,stem,options,answer,analysis,images,
        coalesce(has_answer,0) FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: continue
    rid, seq, qt, st, op, an, al, img, ha = d
    st, op, an, al, img = st or "", op or "", an or "", al or "", img or ""
    n += 1
    qd = {"id": int(qid), "resource_id": rid, "seq": seq, "qtype": qt, "stem": st,
          "options": op, "answer": an, "analysis": al, "images": img, "has_answer": ha,
          "pickable": 0, "_subject": smap.get(rid, "")}
    try: flags = qa.check_q(qd)
    except Exception: flags = []
    blocks = [f for f, sev, _ in flags if f in BLOCK]
    sev2 = [f for f, sev, _ in flags if sev == 2]
    sev0 = [f for f, sev, _ in flags if sev == 0]
    for f, _, _ in flags: code_freq[f] += 1

    # 预判修复动作
    fixes = []
    # img_close：抹闭合对后剩余断头，完整扩展名且落地
    idx = []
    try:
        for x in json.loads(img or "[]"):
            idx.append((str(x), os.path.exists(os.path.join(MEDIA, str(rid), str(x)))))
    except Exception: idx = []
    for fld in ("stem", "options", "answer", "analysis"):
        v = {"stem": st, "options": op, "answer": an, "analysis": al}[fld]
        vv = CLOSED.sub("", v)
        for mo in OPEN.finditer(vv):
            tok = mo.group(1)
            if EXT.search(tok) and os.path.exists(os.path.join(MEDIA, str(rid), tok)):
                fixes.append(("img_close", fld)); act["img_close"] += 1
    # strip_ans：sev0 可剥
    try:
        h = qa.c_stem_has_ans(qd, {})
        if isinstance(h, dict) and h.get("sev") == 0 and h.get("patch"):
            fixes.append(("strip_ans", "stem")); act["strip_ans"] += 1
    except Exception: pass
    # mixed_tail：判据命中
    if TM.search(al):
        try:
            m = qa.c_analysis_mixed(qd, {})
            if m: fixes.append(("mixed_tail", "analysis")); act["mixed_tail"] += 1
        except Exception: pass

    if blocks:
        stat["block"] += 1
        block_rows.append((qid, rid, qt, ha, "block:" + "/".join(sorted(set(blocks))),
                           "|".join(f for f,_,_ in flags), st, op, an, al, img, fixes))
    elif fixes:
        stat["可修复"] += 1
        fix_rows.append((qid, rid, qt, ha, "fix", "|".join(f for f,_,_ in flags), st, op, an, al, img, fixes))
    elif sev2:
        stat["warn_only"] += 1
        clean_rows.append((qid, rid, qt, ha, "warn:" + "/".join(sev2), "", st, op, an, al, img, fixes))
    else:
        stat["clean"] += 1
        clean_rows.append((qid, rid, qt, ha, "clean", "", st, op, an, al, img, fixes))

print("分层", dict(stat))
print("修复动作预判", dict(act))
print("flag 频次", dict(code_freq.most_common()))

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
def dump(name, items):
    out = os.path.join(EXP, f"keep_review_{name}_{stamp}.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid","rid","qtype","has_answer","kind","flags","stem","options","answer","analysis","images","fixes"])
        for qid, rid, qt, ha, k, fl, st, op, an, al, img, fixes in items:
            w.writerow([qid, rid, qt, ha, k, fl, st[:200], op[:200], an[:80], al[:120], img,
                        "|".join(f"{a}:{f}" for a, f in fixes)])
    print(name, out, len(items))
dump("block", block_rows); dump("fix", fix_rows); dump("clean", clean_rows)
con.close()
