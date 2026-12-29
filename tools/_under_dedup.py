# -*- coding: utf-8 -*-
"""卷内同题合并 v2：题目段与解析段重复的题，保留「原卷靠前」的一条，把答案/解析搬过来，
删掉重复条，seq 重排 1..N。
用法: python tools/_under_dedup.py --from-json data/export/重解_rids.json          # dry
      python tools/_under_dedup.py --from-json ... --write
规则: 归一化题干（去空白，取前 120 字）完全一致 且 长度>=20 才判同题；
      保留 seq 最小的一条（保证卷面顺序跟着原卷走），答案/解析取组内第一个非空的。
"""
import os, sys, re, json, time, sqlite3
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)

WRITE = "--write" in sys.argv


def norm(s):
    s = re.sub(r"\s+", "", s or "")
    return re.sub(r"[\u3000\xa0]", "", s)


def plan(conn, rid):
    conn.row_factory = sqlite3.Row
    qs = [dict(x) for x in conn.execute(
        "SELECT id,seq,qtype,stem,answer,analysis,has_answer FROM questions WHERE resource_id=? ORDER BY seq",
        (rid,))]
    d = {}
    for q in qs:
        k = norm(q["stem"])[:120]
        if len(k) < 20:
            continue
        d.setdefault(k, []).append(q)
    drop, merges = [], []
    for k, g in d.items():
        if len(g) < 2:
            continue
        keep = min(g, key=lambda q: q["seq"])
        donors = [q for q in g if q["id"] != keep["id"]]
        ans = keep["answer"] or next((x["answer"] for x in donors if x["answer"]), "")
        ana = keep["analysis"] or next((x["analysis"] for x in donors if x["analysis"]), "")
        merges.append({"keep": keep["id"], "drop": [x["id"] for x in donors],
                       "ans": ans if ans != (keep["answer"] or "") else None,
                       "ana": ana if ana != (keep["analysis"] or "") else None})
        drop += [x["id"] for x in donors]
    drop_set = set(drop)
    stay = [q for q in qs if q["id"] not in drop_set]
    return qs, stay, drop, merges


def main():
    rids = []
    if "--rids" in sys.argv:
        rids = [int(x) for x in sys.argv[sys.argv.index("--rids") + 1].split(",")]
    if "--from-json" in sys.argv:
        rids += [int(x) for x in json.load(open(sys.argv[sys.argv.index("--from-json") + 1], encoding="utf-8"))]
    conn = sqlite3.connect(r"data/app.db", timeout=60)
    conn.execute("PRAGMA journal_mode=WAL")
    log = open(r"data\_under_dedup.log", "a", encoding="utf-8")
    log.write("\n===== %s 卷 %d write=%s =====\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), len(rids), WRITE))
    tot_drop = tot_fill = 0
    n_vol = 0
    bak = []
    for rid in rids:
        qs, stay, drop, merges = plan(conn, rid)
        if not drop:
            continue
        nfill = sum(1 for m in merges if m["ans"])
        n_vol += 1
        tot_drop += len(drop)
        tot_fill += nfill
        log.write("卷%d %d->%d 删%d 补答%d\n" % (rid, len(qs), len(stay), len(drop), nfill))
        if not WRITE:
            continue
        bak.append({"rid": rid, "merges": merges,
                    "dropped": [x for x in qs if x["id"] in set(drop)],
                    "before": len(qs), "after": len(stay)})
        with conn:
            for m in merges:
                if m["ans"] or m["ana"]:
                    if m["ans"]:
                        conn.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (m["ans"], m["keep"]))
                    if m["ana"]:
                        conn.execute("UPDATE questions SET analysis=? WHERE id=?", (m["ana"], m["keep"]))
            for i in drop:
                conn.execute("DELETE FROM question_fp WHERE qid=?", (i,))
                conn.execute("DELETE FROM questions WHERE id=?", (i,))
            for n, q in enumerate(stay, 1):
                conn.execute("UPDATE questions SET seq=-? WHERE id=?", (q["seq"] if q["seq"] else 1, q["id"]))
            for n, q in enumerate(stay, 1):
                conn.execute("UPDATE questions SET seq=? WHERE id=?", (n, q["id"]))
            na = conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (rid,)).fetchone()[0]
            conn.execute("UPDATE resources SET question_count=?, answer_count=? WHERE id=?", (len(stay), na, rid))
    log.write("合计 卷%d 删%d 补答%d\n" % (n_vol, tot_drop, tot_fill))
    log.close()
    if WRITE and bak:
        p = r"data\backup\卷内同题合并_%s.json" % time.strftime("%Y%m%d_%H%M%S")
        json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        print("备份", p, len(bak), "卷")
    print("合计 涉及卷 %d | 删 %d 题 | 补答案 %d 条" % (n_vol, tot_drop, tot_fill))


if __name__ == "__main__":
    main()
