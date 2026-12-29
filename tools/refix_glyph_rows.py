# -*- coding: utf-8 -*-
"""小字号字符被切成独立行（#1951532）：对命中卷重解析并回写。

判据（池内 pickable=1）：
  stem 含「\\n、\\n」（顿号落单）且 含「\\n[A-H]\\n」（单字母独占一行）
y_tolerance 3→4 已在 textkit.extract_pdf 里改掉，这里只负责把存量卷重跑一遍。

用法：
  python tools\refix_glyph_rows.py scan          # 出清单 CSV
  python tools\refix_glyph_rows.py run 5         # 只跑前 5 卷（测速）
  python tools\refix_glyph_rows.py run 0         # 全跑
"""
import sys, os, re, json, time, shutil, sqlite3

sys.path.insert(0, r"E:\jin\netclass")
DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\字符切行错位_20261205.csv"
NL = chr(10)
LET = re.compile(r"(?:^|\n)[A-H][ \t]*(?=\n|$)")
IMGRE = re.compile(r"【IMG:([^】]+)】")


def targets(conn):
    rows = conn.execute(
        "select id,resource_id,stem from questions where pickable=1 and stem like ?",
        ("%" + NL + "、" + NL + "%",)).fetchall()
    rids = []
    for qid, rid, stem in rows:
        if LET.search(stem or "") and rid not in rids:
            rids.append(rid)
    return rids


def scan():
    conn = sqlite3.connect(DB)
    rids = targets(conn)
    with open(OUT, "w", encoding="utf-8-sig") as f:
        f.write("卷id,卷名,扩展名,学科,题数,命中题数\n")
        for rid in rids:
            r = conn.execute("select name,ext,subject,question_count from resources where id=?", (rid,)).fetchone()
            n = conn.execute("select count(*) from questions where resource_id=? and pickable=1 and stem like ?",
                             (rid, "%" + NL + "、" + NL + "%")).fetchone()[0]
            f.write("%d,%s,%s,%s,%s,%s\n" % (rid, (r[0] or "").replace(",", "，"), r[1], r[2], r[3], n))
    print("清单", len(rids), "卷 ->", OUT)


def run(limit=0):
    import parser
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rids = targets(conn)
    if limit:
        rids = rids[:limit]
    log = open(OUT, "w", encoding="utf-8-sig")
    log.write("卷id,卷名,状态,更新题数,缺图题数,耗时秒,说明\n")
    # 回写前的原始行一律先落盘，出错可逐卷还原
    BK = r"E:\jin\netclass\data\export\_glyph_bak"
    os.makedirs(BK, exist_ok=True)
    tot_up = 0
    for i, rid in enumerate(rids, 1):
        t0 = time.time()
        res = dict(conn.execute("select * from resources where id=?", (rid,)).fetchone())
        old = {r["seq"]: dict(r) for r in conn.execute(
            "select id,seq,stem,options,answer,analysis,images from questions where resource_id=?", (rid,))}
        bp = os.path.join(BK, "%d.json" % rid)
        if not os.path.exists(bp):
            json.dump(list(old.values()), open(bp, "w", encoding="utf-8"), ensure_ascii=False)
        name = (res.get("name") or "").replace(",", "，")
        try:
            st, qs, msg = parser.parse_resource(res)[:3]
        except Exception as e:
            log.write("%d,%s,失败,0,0,%.0f,%s\n" % (rid, name, time.time() - t0, str(e)[:60]))
            log.flush()
            continue
        if st != "parsed" or not qs:
            log.write("%d,%s,跳过,0,0,%.0f,%s\n" % (rid, name, time.time() - t0, st))
            log.flush()
            continue
        # 缺图检查：新内容引用的文件名必须在 media 里存在，否则整卷不动
        miss = []
        for q in qs:
            txt = (q.get("stem") or "") + "".join(q.get("options") or []) + "".join(q.get("images") or [])
            for fn in set(IMGRE.findall(txt)):
                if not os.path.exists(os.path.join(MEDIA, str(rid), fn)):
                    miss.append(fn)
        if miss:
            log.write("%d,%s,缺图跳过,0,%d,%.0f,%s\n" % (rid, name, len(set(miss)), time.time() - t0,
                                                      "|".join(sorted(set(miss)))[:80]))
            log.flush()
            continue
        upd = 0
        for q in qs:
            o = old.get(q.get("seq"))
            if not o:
                continue
            imgs = q.get("images") or []
            ex = json.loads(o["images"]) if o["images"] else []
            if q.get("stem") == o["stem"] and sorted(imgs) == sorted(ex):
                continue
            conn.execute("update questions set stem=?,options=?,answer=?,analysis=?,images=? where id=?",
                         (q.get("stem"), json.dumps(q.get("options") or [], ensure_ascii=False),
                          q.get("answer"), q.get("analysis"),
                          json.dumps(imgs, ensure_ascii=False), o["id"]))
            upd += 1
        conn.commit()
        tot_up += upd
        log.write("%d,%s,ok,%d,0,%.0f,\n" % (rid, name, upd, time.time() - t0))
        log.flush()
        print("[%d/%d] rid=%d %s 更新 %d 题 %.0fs" % (i, len(rids), rid, name[:24], upd, time.time() - t0), flush=True)
    log.close()
    print("完成，共更新", tot_up, "题")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "scan"
    if mode == "scan":
        scan()
    else:
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
