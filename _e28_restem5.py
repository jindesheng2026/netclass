# -*- coding: utf-8 -*-
"""D423 v5：只在「题号结构完整」的卷按题号回填题干；题号缺失/合并/答案册一律定性出池"""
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
BADHEAD = re.compile(r"^【(?:标答|答案|解析|详解|点评|分析|考点|专题|解答|小题)】")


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
    i = m[seq]; out = []; j = i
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


def main():
    apply = "--apply" in sys.argv
    q = json.load(open(os.path.join(EXP, "题干整段是解析_可重抽队列_20261215.json"), encoding="utf-8"))["src_is_paper"]
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    groups = {}
    for it in q:
        groups.setdefault(it["rid"], []).append(it)
    ok, drop, gate_fail = [], [], []
    for rid, items in groups.items():
        path = items[0]["path"]
        rows = con.execute("select id, seq, stem from questions where resource_id=?", (rid,)).fetchall()
        normal = [r for r in rows if not BADHEAD.match((r[2] or "").strip())]
        try:
            lines = load(rid, path) if path and os.path.exists(path) else None
        except Exception:
            lines = None
        m = nummap(lines) if lines else {}
        contiguous = bool(m) and max(m) == len(m) and len(set(range(1, len(m) + 1)) - set(m)) == 0
        reliable = bool(lines) and len(m) >= 5 and contiguous and abs(len(normal) - len(m)) <= 2
        for it in items:
            old, seq = con.execute("select stem, seq from questions where id=?", (it["id"],)).fetchone()
            if not reliable:
                gate_fail.append((it["id"], rid, seq, "reliable_卷=%s 题号数=%d 正常题=%d" % (bool(lines), len(m), len(normal)))); continue
            cand, idx = cand_by_num(lines, m, seq)
            c = norm(cand or "")
            if not cand:
                drop.append((it["id"], rid, seq, "no_num_or_marker")); continue
            sibling = con.execute("select count(*) from questions where resource_id=? and id<>? and stem like ?", (rid, it["id"], "%" + c[:14] + "%")).fetchone()[0]
            good = (12 <= len(c) <= 700 and MK.search(cand) is None and not BADHEAD.match(cand)
                    and c != norm(old) and sibling == 0
                    and re.search(r"(？|。|（|\(|求|下列|如图|____|______|求证|计算)", cand))
            if good:
                ok.append((it["id"], rid, seq, old, cand))
            else:
                drop.append((it["id"], rid, seq, "reject:%s%s" % ("dup" if sibling else "", c[:30])))
    print("回填", len(ok), "｜定性出池", len(drop), "｜卷结构不可信", len(gate_fail))
    for x in ok:
        print("OK", x[0], "rid", x[1], "seq", x[2], "->", repr(x[4][:80]))
    fp = os.path.join(EXP, "D423_重抽核对台账_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"fix": ok, "drop": drop, "gate_fail": gate_fail}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply:
        con.execute("create table if not exists _d423_stem_bak (id integer primary key, stem text, pickable int, txt_bad int, txt_reason text)")
        con.execute("create table if not exists _d423_dead_bak (id integer primary key, txt_reason text)")
        if ok:
            bak = []
            for i, r, s, o, n in ok:
                row = con.execute("select pickable, txt_bad, txt_reason from questions where id=?", (i,)).fetchone()
                bak.append((i, o, row[0], row[1], row[2]))
            con.executemany("insert or replace into _d423_stem_bak values (?,?,?,?,?)", bak)
            con.executemany("update questions set stem=?, pickable=1, txt_bad=0, txt_reason='' where id=?", [(n, i) for i, r, s, o, n in ok])
        dead = [(x[0], '解析段残块(原卷无对应独立题干)') for x in drop] + \
               [(x[0], '解析段残块(卷题号不可信)') for x in gate_fail]
        con.executemany("insert or replace into _d423_dead_bak values (?,?)",
                        [(i, con.execute("select txt_reason from questions where id=?", (i,)).fetchone()[0]) for i, _ in dead])
        con.executemany("update questions set txt_reason=? where id=?", [(r, i) for i, r in dead])
        con.commit(); print("已回填", len(ok), "｜改因", len(dead))


if __name__ == "__main__":
    main()
