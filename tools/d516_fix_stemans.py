# -*- coding: utf-8 -*-
"""D516 复扫漏网修复：只收 stem_has_ans 判据 dict 内 sev0+patch；img_head 无 patch 死路留档。
DRY=1 只统计导出对照；DRY=0 备份 + 写库修复 + 挂 flag。"""
import sqlite3, os, sys, time, csv, collections, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
DRY = os.environ.get("DRY", "1") == "1"

if DRY:
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    con.row_factory = sqlite3.Row
else:
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA busy_timeout=300000")

IMG_OK = re.compile(u'【IMG:[^】\\n]{1,160}】')
IMG_ANY = u'【IMG:'

# D516 人工回库重读确认：题干公式层塌陷 / 答案残片 / 答案错位碎片，文本层修不回，转留档不进 fix
EXCLUDE = {1202005, 1202870, 1202866, 1698862, 1701473, 1784477, 2192980, 1202729, 1196197}

smap = qa._subject_map(con)
fix, one, keep = [], [], []
for r in con.execute("SELECT id,resource_id,seq,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1"):
    d = {k: r[k] for k in r.keys()}
    d["_subject"] = smap.get(d["resource_id"], "")
    for flag, sev, det in qa.check_q(d):
        if flag not in ("stem_has_ans", "img_head"):
            continue
        # img_head：判据只返回纯字符串、无 patch（图未落地，死路留档），不进可修
        if flag == "img_head":
            keep.append((d["id"], d["resource_id"], flag, 2, (d["answer"] or "").strip(),
                         (d["stem"] or ""), "IMG 断头未闭合，图未落地留档", {}))
            continue
        # stem_has_ans：det 必须是 dict，取内部 sev/patch
        if not isinstance(det, dict):
            keep.append((d["id"], d["resource_id"], flag, 2, (d["answer"] or "").strip(),
                         (d["stem"] or ""), str(det)[:60], {}))
            continue
        detail = det.get("detail", "")
        sd = det.get("sev", sev)
        patch = det.get("patch", {}) or {}
        row = (d["id"], d["resource_id"], flag, sd, (d["answer"] or "").strip(),
               (d["stem"] or ""), detail, patch)
        if sd == 0 and patch.get("stem") and d["id"] not in EXCLUDE:
            fix.append(row)
        elif sd == 1:
            one.append(row)
        else:
            keep.append((row[0], row[1], row[2], 2, row[4], row[5], row[6], row[7]))

print("可修(sev0):", len(fix), " 拦截(sev1):", len(one), " 留档(sev2):", len(keep))
print("  可修分族:", dict(collections.Counter(x[2] for x in fix)))
print("  拦截分族:", dict(collections.Counter(x[2] for x in one)))

os.makedirs(EXP, exist_ok=True)
with open(os.path.join(EXP, "d516_fix_stemans.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "rid", "flag", "sev", "answer", "stem_old", "detail", "patch"])
    for x in fix + one + keep:
        w.writerow([x[0], x[1], x[2], x[3], x[4], (x[5] or "").replace("\n", " "),
                    x[6][:80], str(x[7])])

print("--- 可修样本 12 条 ---")
for x in fix[:12]:
    print(" #", x[0], x[2], "ans:", x[4][:12], "| 旧:", (x[5] or "").replace("\n", " ")[:42])
    print("     patch:", str(x[7])[:60])
print("--- sev1 拦截 ---")
for x in one:
    print(" #", x[0], x[2], "ans:", x[4][:12], "| 旧:", (x[5] or "").replace("\n", " ")[:42], "|", x[6][:30])

if DRY:
    con.close(); sys.exit(0)

ts = time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _d513_bak(id INTEGER, rid INTEGER, stem TEXT, answer TEXT, ts TEXT)""")
n = 0
blocked = []
findings = []
for qid, rid, flag, sd, ans, stem_old, detail, patch in fix:
    new_stem = patch.get("stem", stem_old)
    new_ans = patch.get("answer", ans)
    # 写库护栏：截断后题干 ≥8 字；题干 IMG 闭合；答案非空
    flat = re.sub(u'\\s+', u'', new_stem)
    n_bad = new_stem.count(IMG_ANY) - len(IMG_OK.findall(new_stem))
    if len(flat) < 8 or n_bad > 0 or not (new_ans or "").strip():
        blocked.append((qid, len(flat), n_bad, bool(new_ans.strip())))
        continue
    con.execute("INSERT INTO _d513_bak VALUES(?,?,?,?,?)", (qid, rid, stem_old, ans, ts))
    has = patch.get("has_answer", None)
    con.execute("UPDATE questions SET stem=?, answer=? WHERE id=?", (new_stem, new_ans, qid))
    if has is not None:
        con.execute("UPDATE questions SET has_answer=? WHERE id=?", (has, qid))
    findings.append({"qid": qid, "rid": rid, "flag": flag, "sev": 0,
                     "detail": "D516 修复:" + detail[:40]})
    n += 1
for qid, rid, flag, sd, ans, stem_old, detail, patch in one:
    findings.append({"qid": qid, "rid": rid, "flag": flag, "sev": 1, "detail": "D516 " + detail[:40]})
qa.save(con, findings, source="d516")
con.commit()
con.close()
print("已写库修复:", n, " 护栏拦截:", len(blocked), blocked[:10], " 挂flag:", len(findings))
