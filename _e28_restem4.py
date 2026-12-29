# -*- coding: utf-8 -*-
"""D423 v4：题号定位 + 相邻性校验（旧解析必须紧跟候选题干，±12 行内）"""
import sqlite3, re, sys, json, os, time
sys.path.insert(0, r"E:\jin\netclass")
import textkit

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
CACHE = os.path.join(EXP, "_d423_lines")
MK = re.compile(r"【(?:标答|答案|解析|详解|点评|分析|考点|专题|解答|小题)】")
NUM = re.compile(r"^[（(]?\s*(\d{1,3})\s*[．.、）)]")
NUMN = re.compile(r"\s(\d{1,3})\s*[．.、]")
HEAD = re.compile(r"^[一二三四五六七八九十]+[、．.]")
IMG = re.compile(r"【IMG:[^】]*】")


def norm(s):
    return re.sub(r"\s+", "", IMG.sub("", s or ""))


def load(rid, path):
    cf = os.path.join(CACHE, "%d.txt" % rid)
    if os.path.exists(cf):
        return open(cf, encoding="utf-8").read().split("\n")
    tmpmed = os.path.join(EXP, "_d423_media", str(rid)); os.makedirs(tmpmed, exist_ok=True)
    lines = textkit.extract_text_lines(path, tmpmed, "p%d" % rid)
    if isinstance(lines, tuple):
        lines = lines[0]
    lines = [x if isinstance(x, str) else "".join(str(y) for y in x) for x in lines]
    open(cf, "w", encoding="utf-8").write("\n".join(lines))
    return lines


def nummap(lines):
    m = {}
    for i, ln in enumerate(lines):
        mm = NUM.match(ln.strip())
        if mm:
            n = int(mm.group(1))
            if 1 <= n <= 200 and n not in m:
                m[n] = i
    return m


def cand_by_num(lines, m, seq):
    if seq not in m:
        return None, -1
    i = m[seq]
    out, j = [], i
    while j < len(lines) and len("".join(out)) < 800:
        ln = lines[j]
        if j > i and (NUM.match(ln.strip()) or HEAD.match(ln.strip())):
            break
        if j == i and MK.search(ln):
            break
        out.append(ln); j += 1
    if j == i:
        return None, i
    s = MK.split("\n".join(out))[0]
    mm = NUMN.search(s)
    if mm:
        s = s[:mm.start()]
    return s.strip(), i


def near_old(nlines, start, old, width=13):
    key = norm(old)
    for off in (0, 20, 40, 60):
        k = key[off:off + 24]
        if len(k) < 12:
            break
        for j in range(max(0, start - 2), min(len(nlines), start + width)):
            if k in nlines[j]:
                return j
    return -1


def main():
    apply = "--apply" in sys.argv
    q = json.load(open(os.path.join(EXP, "题干整段是解析_可重抽队列_20261215.json"), encoding="utf-8"))["src_is_paper"]
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    groups = {}
    for it in q:
        groups.setdefault(it["rid"], []).append(it)
    ok, miss, rel = [], [], []
    for rid, items in groups.items():
        path = items[0]["path"]
        if not path or not os.path.exists(path):
            miss += [(it["id"], rid, it["seq"], "src_missing") for it in items]; continue
        try:
            lines = load(rid, path)
        except Exception:
            miss += [(it["id"], rid, it["seq"], "extract_fail") for it in items]; continue
        m = nummap(lines); nlines = [norm(x) for x in lines]
        for it in items:
            old, seq = con.execute("select stem, seq from questions where id=?", (it["id"],)).fetchone()
            cand, idx = cand_by_num(lines, m, seq)
            c = norm(cand or "")
            if not cand or idx < 0:
                miss.append((it["id"], rid, seq, "no_num")); continue
            if not (12 <= len(c) <= 700 and MK.search(cand) is None and c != norm(old)
                    and re.search(r"(？|。|（|\(|求|下列|如图|____|______|求证|计算)", cand)):
                miss.append((it["id"], rid, seq, "cand_reject:%s" % c[:30])); continue
            j = near_old(nlines, idx, old)
            if j < 0:
                miss.append((it["id"], rid, seq, "old_not_adjacent")); continue
            rel.append((it["id"], rid, seq, old, cand))
    print("题号命中且解析相邻（可信）", len(rel), "｜其余", len(miss))
    for x in rel:
        print("OK", x[0], "rid", x[1], "seq", x[2], "\n  ->", repr(x[4][:90]))
    fp = os.path.join(EXP, "D423_重抽核对台账_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"fix": rel, "no_fix": miss}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply and rel:
        con.execute("create table if not exists _d423_stem_bak (id integer primary key, stem text, pickable int, txt_bad int, txt_reason text)")
        bak = []
        for i, r, s, o, n in rel:
            row = con.execute("select pickable, txt_bad, txt_reason from questions where id=?", (i,)).fetchone()
            bak.append((i, o, row[0], row[1], row[2]))
        con.executemany("insert or replace into _d423_stem_bak values (?,?,?,?,?)", bak)
        con.executemany("update questions set stem=?, pickable=1, txt_bad=0, txt_reason='' where id=?", [(n, i) for i, r, s, o, n in rel])
        con.commit(); print("已回填", len(rel))


if __name__ == "__main__":
    main()
