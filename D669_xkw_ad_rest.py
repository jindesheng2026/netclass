#!/usr/bin/env python3
"""D669：D548 同族另 3 个学科网广告 MD5 从题库引用中摘除。

MD5：人像二维码 afaaa677… / 71db5c83…、反盗版维权声明 375afab2…
渲染侧已在 imgkind._WM_MD5 隐藏；本脚本把 DB 的 stem / analysis / answer / images
引用一并清掉，口径与 D548 一致（只摘独占行或字段尾部，正文中间的保守跳过）。
默认 dry-run；--apply 整行备份 + _pool_del_bak_full + q_review_log 落盘。
"""
import datetime
import hashlib
import json
import os
import re
import sqlite3
import sys

ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import config  # noqa: E402

CODE = "D669-XKW-R"
TARGET = {
    "afaaa67792a83fafb402049c95e408c0": "人像二维码(大)",
    "71db5c8385b2a26d60d384f412340e6a": "人像二维码(小)",
    "375afab25193e7bfe50a55473ab2a29a": "反盗版维权声明",
}
CACHE = os.path.join(ROOT, "data", "backup", "ad_rest_hits.json")
IMG_RE = re.compile(r"【IMG:([^】]+)】")


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def clean_text(text, fns):
    if not text:
        return text, 0, True
    n, ok = 0, True
    for fn in fns:
        tag = "【IMG:%s】" % fn
        s, k = re.subn(r"(?m)^[ \t]*" + re.escape(tag) + r"[ \t]*\n?", "", text)
        n += k
        s, k2 = re.subn(r"[ \t]*" + re.escape(tag) + r"[ \t]*$", "", s)
        n += k2
        text = s
        if tag in text:
            ok = False
    return (text.rstrip() if n and ok else text), n, ok


def find_hits(conn):
    """单次扫描 DB 引用过的图片名，计算 MD5 命中；结果缓存便于复核与重跑。"""
    if os.path.exists(CACHE):
        d = json.load(open(CACHE, encoding="utf-8"))
        return {k.split("|", 1)[-1]: TARGET[h] for k, h in d.items() if h in TARGET}
    seen = {}
    for rid, imgs, stem, ana in conn.execute(
            "SELECT resource_id,images,stem,analysis FROM questions "
            "WHERE images<>'[]' AND (images LIKE '%.jpeg%' OR stem LIKE '%.jpeg%' OR analysis LIKE '%.jpeg%')"):
        names = []
        try:
            a = json.loads(imgs or "[]")
            if isinstance(a, list):
                names = [str(x) for x in a]
        except (ValueError, TypeError):
            pass
        names += IMG_RE.findall((stem or "") + "\n" + (ana or ""))
        for fn in set(names):
            if not fn.lower().endswith(".jpeg"):
                continue
            m = re.match(r"^p(\d+)_", fn)
            if m and (m.group(1), fn) not in seen:
                p = os.path.join(config.MEDIA_DIR, m.group(1), fn)
                seen[(m.group(1), fn)] = md5(p) if os.path.isfile(p) else ""
    hits = {fn: h for (_r, fn), h in seen.items() if h in TARGET}
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump({"%s|%s" % (r, fn): h for (r, fn), h in seen.items()},
              open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    print("核验唯一 jpeg %d 份，命中同族广告 %d 份" % (len(seen), len(hits)))
    for fn, label in sorted(hits.items(), key=lambda x: x[1])[:12]:
        print("  ", fn, label)
    return hits


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(r"file:%s?mode=ro" % config.DB_PATH, uri=True)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA busy_timeout=180000")
    hits = find_hits(con)
    if not hits:
        print("无命中，退出"); con.close(); return
    adfns = set(hits)
    needle = re.compile("|".join(re.escape(x) for x in adfns))
    rows = []
    for q in con.execute("""SELECT * FROM questions WHERE stem LIKE '%.jpeg%'
                            OR analysis LIKE '%.jpeg%' OR answer LIKE '%.jpeg%'
                            OR images LIKE '%.jpeg%'"""):
        if any(needle.search(q[k] or "") for k in ("stem", "analysis", "answer", "images")):
            rows.append(q)
    plan, skipped = [], []
    for q in rows:
        fn_hit = [fn for fn in adfns if any(fn in (q[k] or "") for k in
                                            ("stem", "analysis", "answer", "images"))]
        ns, n1, ok1 = clean_text(q["stem"], fn_hit)
        na, n2, ok2 = clean_text(q["analysis"], fn_hit)
        nans, n3, ok3 = clean_text(q["answer"], fn_hit)
        if not (ok1 and ok2 and ok3):
            skipped.append(q["id"]); continue
        try:
            imgs = json.loads(q["images"] or "[]")
        except (ValueError, TypeError):
            skipped.append(q["id"]); continue
        newimgs = [x for x in imgs if x not in adfns]
        n4 = len(imgs) - len(newimgs)
        if not (n1 + n2 + n3 + n4):
            continue
        plan.append((q, ns, na, nans, json.dumps(newimgs, ensure_ascii=False), fn_hit, (n1, n2, n3, n4)))
    print("引用题 %d；可清理 %d；跳过 %d；摘除次数(stem/analysis/answer/images)=%s" %
          (len(rows), len(plan), len(skipped),
           tuple(sum(p[6][i] for p in plan) for i in range(4))))
    if not apply:
        print("[dry-run] 未写库。--apply 落盘。")
        con.close(); return
    con.close()
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bk = os.path.join(config.DATA_DIR, "backup", "d669_xkw_rest_" + ts)
    os.makedirs(bk, exist_ok=True)
    w = sqlite3.connect(config.DB_PATH, timeout=600)
    w.execute("PRAGMA busy_timeout=600000")
    for q, ns, na, nans, imgj, fn_hit, cnt in plan:
        qid = q["id"]
        json.dump(dict(q), open(os.path.join(bk, "%d.json" % qid), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
                     VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                  (qid, q["resource_id"], CODE, q["qtype"], q["has_answer"], q["stem"],
                   q["options"], q["answer"], q["analysis"], q["images"], ts))
        w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                     VALUES(?,?,?,?,?,?,?)""",
                  (qid, q["resource_id"], CODE, "FIX",
                   "摘除同族学科网广告 %s（stem/analysis/answer/images %s）；答案与选项未改"
                   % (",".join(fn_hit), cnt), "d669", ts))
        w.execute("UPDATE questions SET stem=?,analysis=?,answer=?,images=? WHERE id=?",
                  (ns, na, nans, imgj, qid))
    w.commit(); w.close()
    print("已落盘 %d 题；整行备份 %s" % (len(plan), bk))


if __name__ == "__main__":
    main()
