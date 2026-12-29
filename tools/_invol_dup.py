# -*- coding: utf-8 -*-
"""卷内重复题检查：归一化题干完全相同的题视为重复，保留带答案/题干更长的一条。
用法: python tools/_invol_dup.py --rids 1,2,3   # 只查
      python tools/_invol_dup.py --csv          # 扫全库题数>20且卷内重复的卷
"""
import os, sys, re, json, sqlite3
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)

def norm(s):
    s = re.sub(r"\s+", "", s or "")
    s = re.sub(r"[\u3000\xa0]", "", s)
    return s

def groups(rows):
    """返回 [[row,...], ...] 每组内部归一化题干相同"""
    d = {}
    for r in rows:
        k = norm(r["stem"])[:120]
        if len(k) < 20:      # 短题干（"计算："）不参与
            continue
        d.setdefault(k, []).append(r)
    return [g for g in d.values() if len(g) > 1]

def main():
    c = sqlite3.connect(r"data/app.db", timeout=60)
    c.row_factory = sqlite3.Row
    if "--csv" in sys.argv:
        rows = c.execute("SELECT id,name,question_count FROM resources WHERE question_count>=20").fetchall()
        out = []
        for r in rows:
            qs = [dict(x) for x in c.execute(
                "SELECT id,seq,qtype,stem,answer,has_answer FROM questions WHERE resource_id=?", (r["id"],))]
            g = groups(qs)
            if g:
                out.append({"rid": r["id"], "name": r["name"][:70], "nq": r["question_count"],
                            "dup_groups": len(g), "dup_q": sum(len(x) - 1 for x in g)})
        json.dump(out, open(r"data\export\卷内重复_扫描.json", "w", encoding="utf-8"), ensure_ascii=False)
        print("卷内重复卷数", len(out), "可删题", sum(x["dup_q"] for x in out))
        for x in out[:20]:
            print(x)
        return
    rids = sys.argv[sys.argv.index("--rids") + 1].split(",")
    for rid in rids:
        rid = int(rid)
        qs = [dict(x) for x in c.execute(
            "SELECT id,seq,qtype,stem,answer,has_answer FROM questions WHERE resource_id=? ORDER BY seq", (rid,))]
        g = groups(qs)
        print("卷", rid, "题", len(qs), "重复组", len(g), "多余", sum(len(x) - 1 for x in g))
        for grp in g[:4]:
            print("   组: " + " / ".join("#%s seq%s ans=%d" % (x["id"], x["seq"], x["has_answer"]) for x in grp))

if __name__ == "__main__":
    main()
