# -*- coding: utf-8 -*-
"""D423 v2：按题号在原卷重抽题干（seq → 原卷「N．」行），截到解析标记前"""
import sqlite3, re, sys, json, os, time
sys.path.insert(0, r"E:\jin\netclass")
import textkit

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
CACHE = os.path.join(EXP, "_d423_lines")
MK = re.compile(r"【(?:标答|答案|解析|详解|点评|分析|考点|专题|解答|小题)】")
NUM = re.compile(r"^[（(]?\s*(\d{1,3})\s*[．.、）)]")
HEAD = re.compile(r"^[一二三四五六七八九十]+[、．.]")
IMG = re.compile(r"【IMG:[^】]*】")


def norm(s):
    return re.sub(r"\s+", "", IMG.sub("", s or ""))


def load(rid, path):
    cf = os.path.join(CACHE, "%d.txt" % rid)
    if os.path.exists(cf):
        return open(cf, encoding="utf-8").read().split("\n")
    tmpmed = os.path.join(EXP, "_d423_media", str(rid))
    os.makedirs(tmpmed, exist_ok=True)
    lines = textkit.extract_text_lines(path, tmpmed, "p%d" % rid)
    if isinstance(lines, tuple):
        lines = lines[0]
    lines = [x if isinstance(x, str) else "".join(str(y) for y in x) for x in lines]
    os.makedirs(CACHE, exist_ok=True)
    open(cf, "w", encoding="utf-8").write("\n".join(lines))
    return lines


def nummap(lines):
    m = {}
    for i, ln in enumerate(lines):
        mm = NUM.match(ln.strip())
        if mm:
            n = int(mm.group(1))
            if 1 <= n <= 60 and n not in m:
                m[n] = i
    return m


def cand_by_num(lines, m, seq):
    if seq not in m:
        return None
    i = m[seq]
    out = []
    j = i
    while j < len(lines) and len("".join(out)) < 800:
        ln = lines[j]
        if j > i:
            if NUM.match(ln.strip()) or HEAD.match(ln.strip()):
                break
            if MK.search(ln):  # 解析开始且已有内容
                break
        out.append(ln)
        j += 1
    s = "\n".join(out)
    return MK.split(s)[0].strip()


def main():
    apply = "--apply" in sys.argv
    rid_filter = None
    if "--rids" in sys.argv:
        rid_filter = [int(x) for x in sys.argv[sys.argv.index("--rids") + 1].split(",")]
    q = json.load(open(os.path.join(EXP, "题干整段是解析_可重抽队列_20261215.json"), encoding="utf-8"))["src_is_paper"]
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    groups = {}
    for it in q:
        if rid_filter and it["rid"] not in rid_filter:
            continue
        groups.setdefault(it["rid"], []).append(it)
    print("卷", len(groups), "题", sum(len(v) for v in groups.values()))
    ok, bad = [], []
    for rid, items in groups.items():
        path = items[0]["path"]
        if not path or not os.path.exists(path):
            bad += [(it["id"], "src_missing", "") for it in items]; continue
        try:
            lines = load(rid, path)
        except Exception as e:
            bad += [(it["id"], "extract_fail:%s" % e, "") for it in items]; continue
        m = nummap(lines)
        for it in items:
            old, seq = con.execute("select stem, seq from questions where id=?", (it["id"],)).fetchone()
            cand = cand_by_num(lines, m, seq)
            if not cand:
                bad.append((it["id"], "no_num", "seq=%s" % seq)); continue
            c = norm(cand)
            good = (12 <= len(c) <= 700 and MK.search(cand) is None and c != norm(old)
                    and re.search(r"(？|。|（|\(|求|下列|如图|____|______)", cand))
            (ok if good else bad).append((it["id"], rid, seq, old, cand)) if good else bad.append((it["id"], "reject", cand[:50]))
    print("可恢复", len(ok), "｜失败", len(bad))
    for x in ok[:10]:
        print("---", x[0], "rid", x[1], "seq", x[2], "\n  NEW:", repr(x[4][:160]))
    for x in bad[:8]:
        print("BAD", x)
    json.dump({"ok": ok, "bad": bad}, open(os.path.join(EXP, "重抽题干台账_%s.json" % time.strftime("%Y%m%d_%H%M")), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if apply and ok:
        con.execute("create table if not exists _d423_stem_bak (id integer primary key, stem text, pickable int, txt_bad int, txt_reason text)")
        con.executemany("insert or replace into _d423_stem_bak values (?,?,?,?,?)",
                        [(i, o, con.execute("select pickable from questions where id=?", (i,)).fetchone()[0], 1, '题干整段是解析') for i, r, s, o, n in ok])
        con.executemany("update questions set stem=?, pickable=1, txt_bad=0, txt_reason='' where id=?", [(n, i) for i, r, s, o, n in ok])
        con.commit(); print("已恢复", len(ok))


if __name__ == "__main__":
    main()
