# -*- coding: utf-8 -*-
"""D423 终版：325「源是真题卷」逐条按题号回原卷核，能恢复的回填，其余定性为解析段残块永久出池"""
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
        return None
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
        return None
    s = "\n".join(out)
    s = MK.split(s)[0]
    mm = NUMN.search(s)
    if mm:
        s = s[:mm.start()]
    return s.strip()


def main():
    apply = "--apply" in sys.argv
    q = json.load(open(os.path.join(EXP, "题干整段是解析_可重抽队列_20261215.json"), encoding="utf-8"))["src_is_paper"]
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    groups = {}
    for it in q:
        groups.setdefault(it["rid"], []).append(it)
    ok, miss, err = [], [], []
    for rid, items in groups.items():
        path = items[0]["path"]
        if not path or not os.path.exists(path):
            miss += [(it["id"], rid, it["seq"], "src_missing") for it in items]; continue
        try:
            lines = load(rid, path)
        except Exception as e:
            miss += [(it["id"], rid, it["seq"], "extract_fail") for it in items]; continue
        m = nummap(lines)
        for it in items:
            old, seq = con.execute("select stem, seq from questions where id=?", (it["id"],)).fetchone()
            cand = cand_by_num(lines, m, seq)
            c = norm(cand or "")
            good = bool(cand) and 12 <= len(c) <= 700 and MK.search(cand) is None and c != norm(old) \
                and re.search(r"(？|。|（|\(|求|下列|如图|____|______|求证|计算)", cand)
            if good:
                ok.append((it["id"], rid, seq, old, cand))
            elif cand:
                err.append((it["id"], rid, seq, "cand_reject", (cand or "")[:60]))
            else:
                miss.append((it["id"], rid, seq, "no_num" if seq not in m else "line_is_marker"))
    print("可恢复", len(ok), "｜无对应题号", len(miss), "｜候选不合格", len(err))
    for x in ok:
        print("OK", x[0], "rid", x[1], "seq", x[2], "->", repr(x[4][:100]))
    for x in err[:5]:
        print("REJ", x)
    ts = time.strftime("%Y%m%d_%H%M")
    fp = os.path.join(EXP, "D423_重抽核对台账_%s.json" % ts)
    json.dump({"fix": ok, "no_num": miss, "reject": err}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply:
        con.execute("create table if not exists _d423_stem_bak (id integer primary key, stem text, pickable int, txt_bad int, txt_reason text)")
        con.execute("create table if not exists _d423_dead_bak (id integer primary key, txt_reason text)")
        bak = []
        for i, r, s, o, n in ok:
            row = con.execute("select pickable, txt_bad, txt_reason from questions where id=?", (i,)).fetchone()
            bak.append((i, o, row[0], row[2], row[1]))
        con.executemany("insert or replace into _d423_stem_bak values (?,?,?,?,?)", bak)
        con.executemany("update questions set stem=?, pickable=1, txt_bad=0, txt_reason='' where id=?", [(n, i) for i, r, s, o, n in ok])
        dead = [(i,) for i, r, s, r2 in miss] + [(i,) for i, r, s, r2, c in err]
        con.executemany("insert or replace into _d423_dead_bak values (?,?)",
                        [(i, con.execute("select txt_reason from questions where id=?", (i,)).fetchone()[0]) for i, in dead])
        con.executemany("update questions set txt_reason='解析段残块(原卷无对应题号)' where id=?", dead)
        con.commit()
        print("已回填", len(ok), "｜改因", len(dead))


if __name__ == "__main__":
    main()
