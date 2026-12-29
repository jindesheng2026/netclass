# -*- coding: utf-8 -*-
"""全库综合病害复判 dry（单进程，只读）。
结构 check_q + 语义 issue_scan FILTERS + extra(说图没图/根式洞)。
统计各 flag 频次、分档导出 block/fix/warn/clean。"""
import sqlite3, csv, os, re, sys, glob, collections, datetime, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import qa
import issue_scan as IS

DB = os.path.join(ROOT, "data", "app.db"); EXP = os.path.join(ROOT, "data", "export")
MEDIA = os.path.join(ROOT, "data", "media")

IMG_REF = re.compile(r"如图|下图|上图|右图|左图|图中|见图|图①|图②|图③|图所示|图\s*[1-9]")
IMG_TAG = "【IMG:"
SQRT_HOLE = re.compile(r"√\s*[，,。、；;：:）)\n]|√\s*$")
SQRT_TICK = re.compile(r"[（(][^）)]*√|√[^√\n]*[一-鿿]|[一-鿿、]√|√\s*[一-鿿]")

# 语义判据映射：(filter名, flag, sev, 粗筛闸)
# 粗筛闸：对应 issue_scan RULES.judge_sql 的前置条件，避免绕过 SQL 粗筛误报
SEM = [
    ("py_frag_111", "r01_frag", 1, lambda q: True),
    ("py_r02_hold", "r02_ans_mixed", 2, lambda q: q["has_answer"] == 1 and bool(q["answer"])),
    # r03：仅 fill/judge 且答案>18 字
    ("py_r03_exact", "r03_qtype_wrong", 1, lambda q: q["qtype"] in ("fill", "judge") and len(q["answer"]) > 18),
    ("py_ana_dup", "r04_ana_dup", 1, lambda q: len(q["analysis"]) >= 40),
    # r05：仅在池（台账口径）
    ("py_notice_line", "r05_notice", 1, lambda q: q["pickable"] == 1),
    # r07：options 必须为空
    ("py_r07_tail", "r07_no_opt", 1, lambda q: (q["options"] or "") in ("", "[]", "{}")),
    ("py_r09_stem_onlyopt", "r09_stem_onlyopt", 1, lambda q: q["pickable"] == 1),
]

con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
smap = {r[0]: (r[1] or "", r[2] or "") for r in con.execute("SELECT id,subject,grade FROM resources")}

cur = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
    coalesce(has_answer,0),coalesce(pickable,0) FROM questions""")
freq = collections.Counter(); sev_map = {}
block_rows, fix_rows, warn_rows, clean_rows = [], [], [], []
n = 0; err = 0
while True:
    batch = cur.fetchmany(5000)
    if not batch: break
    for id, rid, seq, qt, st, op, an, al, img, ha, pk in batch:
        n += 1
        st, op, an, al, img = st or "", op or "", an or "", al or "", img or ""
        subj, grade = smap.get(rid, ("", ""))
        q = {"id": id, "resource_id": rid, "seq": seq, "qtype": qt, "stem": st,
             "options": op, "answer": an, "analysis": al, "images": img, "has_answer": ha,
             "pickable": pk, "_subject": subj, "_grade": grade}
        flags = []
        try:
            for f, s, d in qa.check_q(q):
                flags.append((f, s, d))
            # 语义
            for fn, flag, sev, gate in SEM:
                try:
                    if gate(q) and IS.FILTERS[fn](st, an, al):
                        flags.append((flag, sev, "语义判据 %s" % flag))
                except Exception:
                    pass
            # extra
            if IMG_REF.search(st) and IMG_TAG not in st and IMG_TAG not in op and IMG_TAG not in al:
                flags.append(("img_ref_absent", 2, "题干提及图但全文无 IMG 引用"))
            if SQRT_HOLE.search(st) and not SQRT_TICK.search(st):
                flags.append(("sqrt_hole", 2, "根号后被开方内容缺失"))
        except Exception as e:
            err += 1; flags = [("scan_error", 1, str(e)[:60])]

        # 分档
        sev1 = [f for f, s, _ in flags if s == 1]
        sev0 = [f for f, s, _ in flags if s == 0]
        sev2 = [f for f, s, _ in flags if s == 2]
        for f, s, d in flags:
            freq[f] += 1; sev_map[f] = s
        rec = (id, rid, qt, ha, pk, "|".join(f for f,_,_ in flags), st, op, an, al, img)
        if sev1:
            block_rows.append(rec)
        elif sev0:
            fix_rows.append(rec)
        elif sev2:
            warn_rows.append(rec)
        else:
            clean_rows.append(rec)
    if n % 100000 == 0: print("  已扫", n, flush=True)

print("全库总数", n, "scan_error", err)
for f, c in freq.most_common():
    print("  %-20s sev=%s %8d" % (f, sev_map[f], c))
print("分档: block", len(block_rows), "fix(sev0)", len(fix_rows), "warn", len(warn_rows), "clean", len(clean_rows))

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
def dump(name, items):
    out = os.path.join(EXP, "allscan_%s_%s.csv" % (name, stamp))
    with open(out, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid","rid","qtype","has_answer","pickable","flags","stem","options","answer","analysis","images"])
        for id,rid,qt,ha,pk,fl,st,op,an,al,img in items:
            w.writerow([id,rid,qt,ha,pk,fl,st[:200],op[:200],an[:80],al[:120],img])
    print(name, out, len(items))
dump("block", block_rows); dump("fix", fix_rows); dump("warn", warn_rows); dump("clean", clean_rows)
con.close()
