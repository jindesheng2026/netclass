# -*- coding: utf-8 -*-
"""origcheck2.py —— 原卷对照 v2：认出「例1 / 变式1-1 / 练2 / 【例】」这类非阿拉伯题号

背景（2026-12-11）：origcheck 只认行首「1．」「12、」形式的题号。数学专项训练卷
大量用「例1」「变式1-1」「巩固练」编号，切不出块 → 整段题被判「卷面 None」，
fail 里 58% 属误伤。v2 在切块时把这类编号也当块起点，并额外给一个「最佳块兜底」
覆盖率（不依赖顺序），两个口径都算，便于区分真错位与判据误伤。

用法:
  python origcheck2.py --rid 25099      # 单卷，双口径
  python origcheck2.py --sample 30      # 抽 30 卷看统计
"""
import argparse
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import origcheck as oc
import map_paper as mp

DB = oc.DB
MINCOV = oc.MINCOV
MIN_PAPER_RATIO = oc.MIN_PAPER_RATIO

MARK_AR = re.compile(r"^(\d{1,3})\s*[．.、]\s*(?=[^\d])")
# 例1 / 例 1 / 变式1-1 / 变式 2-3 / 【例1】 / 练1 / 巩固练2 / 拓展1 / 提优1
MARK_ALT = re.compile(r"^【?\s*(例|变式|练习?|巩固练?|拓展|提优|真题)\s*】?\s*"
                      r"(\d{1,2}(?:\s*[-－—–]\s*\d{1,2})?)\s*[．.、:：]?")
SKIP_SECTION = re.compile(r"^(类型|题型|知识点|方法总结|考点|专题|第[一二三四五六七八九十]+讲)")


def _blocks(lines):
    """返回 (blocks, labels)：blocks[n]={'text':...}，n 为文档顺序序号；labels[n]=人看的标签"""
    blocks, labels = {}, {}
    cur, buf, label = None, [], ""
    seq = 0

    def flush():
        if cur is not None and buf:
            blocks.setdefault(cur, {"text": "".join(buf)})
            labels.setdefault(cur, label)

    for raw in lines:
        t = (raw or "").strip()
        if not t or oc.PAGENO.match(t):
            continue
        if SKIP_SECTION.match(t):
            continue
        m = MARK_AR.match(t)
        if m:
            flush()
            seq += 1
            cur, buf, label = seq, [t], m.group(1)
            continue
        m = MARK_ALT.match(t)
        if m and not MARK_AR.match(t[1:] if t.startswith("【") else t):
            flush()
            seq += 1
            cur, buf, label = seq, [t], (m.group(1) + (m.group(2) or ""))
            continue
        if cur is not None and len(buf) < 400:
            buf.append(t)
    flush()
    return blocks, labels


def check(lines, questions):
    """返回 dict：strict / loose 两套 verdict 与逐题结果"""
    blocks, labels = _blocks(lines)
    if len(blocks) < 3:
        return {"verdict": "noblocks", "verdict_loose": "noblocks", "pairs": [], "blocks": len(blocks)}
    pairs = mp.align(questions, blocks)
    got = {id(q) for q, _n, _c in pairs}
    rows = [(q.get("seq"), labels.get(n) if n else None, cov) for q, n, cov in pairs]
    rows += [(q.get("seq"), None, 0.0) for q in questions if id(q) not in got]
    rows.sort(key=lambda z: (z[0] is None, z[0]))

    def verdict_of(rs):
        ok = sum(1 for _s, _n, c in rs if c >= MINCOV)
        ratio = ok / max(1, len(rs))
        if ratio < MIN_PAPER_RATIO:
            return "fail"
        if any(c < MINCOV for _s, _n, c in rs):
            return "few_bad"
        return "ok"

    # loose：对不上的题，再用「全卷最佳块覆盖率」兜一次（不看顺序，只问这段文字在不在卷面上）
    loose = []
    for s, n, c in rows:
        if c < MINCOV:
            q = next((x for x in questions if x.get("seq") == s), None)
            _bn, bc, _2 = mp.best_block(blocks, (q or {}).get("stem") or "")
            if bc >= MINCOV:
                loose.append((s, labels.get(_bn), bc))
                continue
        loose.append((s, n, c))

    return {"verdict": verdict_of(rows), "verdict_loose": verdict_of(loose),
            "pairs": rows, "pairs_loose": loose, "blocks": len(blocks)}


def check_rid(con, rid, show=False):
    r = con.execute("SELECT path,name FROM resources WHERE id=?", (rid,)).fetchone()
    if not r or not r["path"] or not os.path.exists(r["path"]):
        return None
    qs = [dict(x) for x in con.execute(
        "SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,))]
    if not qs:
        return None
    try:
        import textkit
        lines, _ = textkit.extract_text_lines(r["path"], None, "chk")
    except Exception as e:
        return {"verdict": "read_err", "verdict_loose": "read_err", "pairs": [], "blocks": 0, "err": str(e)[:80]}
    res = check(lines, qs)
    res["name"] = r["name"]
    res["nq"] = len(qs)
    if show:
        bad_s = [p for p in res["pairs"] if p[2] < MINCOV]
        bad_l = [p for p in res["pairs_loose"] if p[2] < MINCOV]
        print(u"卷%d %s  题%d 块%d" % (rid, (r["name"] or "")[:36], len(qs), res["blocks"]))
        print(u"  strict=%s 对不上 %d    loose=%s 对不上 %d"
              % (res["verdict"], len(bad_s), res["verdict_loose"], len(bad_l)))
        for s, n, c in bad_l[:20]:
            print(u"  ✗ seq=%-4s 卷面=%-8s cov=%.2f" % (s, n, c))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rid", type=int)
    ap.add_argument("--sample", type=int, default=0)
    a = ap.parse_args()
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    con.row_factory = sqlite3.Row
    if a.rid:
        check_rid(con, a.rid, show=True)
        return
    rids = [x[0] for x in con.execute(
        "SELECT id FROM resources WHERE ext IN ('.pdf','.docx','.doc') AND question_count>=5 "
        "AND subject='数学' ORDER BY RANDOM() LIMIT ?", (a.sample or 20,))]
    from collections import Counter
    cs, cl = Counter(), Counter()
    for rid in rids:
        r = check_rid(con, rid)
        if r:
            cs[r["verdict"]] += 1
            cl[r["verdict_loose"]] += 1
    print(u"strict: %s" % dict(cs))
    print(u"loose : %s" % dict(cl))


if __name__ == "__main__":
    main()