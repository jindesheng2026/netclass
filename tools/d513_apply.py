# -*- coding: utf-8 -*-
"""D513 题干尾部嵌答案值 —— 批量修复写库。
命中在池 fill/solve，answer 纯数字，题干尾部 为/是+答案值+单位。
sev0：题干答案值还原为填空线 ____，answer 保留；备份旧值到 _d513_bak。
sev2：答案在题干重复出现，保守留档挂 flag，不截。
DRY=1 只统计不写库。
"""
import sqlite3, re, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "app.db")
DRY = os.environ.get("DRY", "1") == "1"

PAT = re.compile(r"([为是]\s*)\d+(?:\.\d+)?\s*(?:cm²|m²|cm|m|s|km|°|元|分|kg|g|%)?[．。\s]*$")
NUM = re.compile(r"^\d+(?:\.\d+)?$")


def main():
    con = sqlite3.connect(DB, timeout=120)
    con.execute("PRAGMA busy_timeout=300000")
    con.execute("""CREATE TABLE IF NOT EXISTS _d513_bak(
        id INTEGER, rid INTEGER, stem TEXT, answer TEXT, ts TEXT)""")
    rows = con.execute(
        """SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.options
           FROM questions q JOIN resources r ON r.id=q.resource_id
           WHERE q.pickable=1""").fetchall()

    fix, keep2, detail_rows = [], [], []
    IMG_TAIL = re.compile(r"(?:\s*【IMG:[^】]*】)+$")
    for q in rows:
        stem, ans = q[3] or "", (q[4] or "").strip()
        if not NUM.match(ans or "") or q[2] not in ("fill", "solve"):
            continue
        tm = IMG_TAIL.search(stem)
        st_body = stem[:tm.start()] if tm else stem
        m = PAT.search(st_body)
        if not m:
            continue
        tn = re.search(r"(\d+(?:\.\d+)?)", st_body[m.start():])
        if not tn or tn.group(1) != ans:
            continue
        qd = {"id": q[0], "resource_id": q[1], "qtype": q[2], "stem": q[3],
              "answer": q[4], "analysis": q[5], "options": q[6]}
        d = qa.c_stem_has_ans(qd, {})
        if d is None:
            continue
        sev = d.get("sev") if isinstance(d, dict) else 1
        patch = d.get("patch", {}) if isinstance(d, dict) else {}
        if sev == 0 and patch.get("stem"):
            fix.append((q[0], q[1], stem, q[4], patch["stem"]))
        else:
            keep2.append((q[0], q[1], ans, d.get("detail", "")[:40]))

    print("D513 可修(sev0):", len(fix), " 留档(sev2):", len(keep2), " DRY=", DRY)
    for x in keep2:
        print("  keep", x)

    if DRY:
        con.close()
        return

    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    n = 0
    for qid, rid, old_stem, ans, new_stem in fix:
        con.execute("INSERT INTO _d513_bak VALUES(?,?,?,?,?)", (qid, rid, old_stem, ans, ts))
        con.execute("UPDATE questions SET stem=? WHERE id=?", (new_stem, qid))
        n += 1
    # 挂 Q21 flag（sev0 已修复；留档 sev2 标记）
    findings = [{"qid": x[0], "rid": x[1], "flag": "stem_has_ans", "sev": 0,
                 "detail": "题干尾部答案值已还原填空线(D513)"} for x in fix]
    findings += [{"qid": x[0], "rid": x[1], "flag": "stem_has_ans", "sev": 2,
                  "detail": "题干多处已填同一答案，留档(D513)"} for x in keep2]
    qa.save(con, findings, source="d513")
    con.commit()
    con.close()
    print("已写库修复:", n, " 挂flag:", len(findings))


if __name__ == "__main__":
    main()
