# -*- coding: utf-8 -*-
"""D423 从原卷重抽「题干整段是解析」的真题干（锚点=现题干开头，向前取到上一个题号）
用法：
  python _e28_restem.py --rids 15188        # 小范围预演
  python _e28_restem.py                    # 全量预演（写缓存）
  python _e28_restem.py --apply
"""
import sqlite3, re, sys, json, os, glob, time
sys.path.insert(0, r"E:\jin\netclass")
import textkit

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
CACHE = os.path.join(EXP, "_d423_lines")
MK = re.compile(r"【(?:标答|答案|解析|详解|点评|分析|考点|专题|解答|小题)】")
NUM = re.compile(r"^[（(]?\s*\d{1,3}\s*[．.、）)]")
HEAD = re.compile(r"^[一二三四五六七八九十]+[、．.]")
IMG = re.compile(r"【IMG:[^】]*】")


def norm(s):
    return re.sub(r"\s+", "", IMG.sub("", s or ""))


def get_lines(rid, path):
    os.makedirs(CACHE, exist_ok=True)
    cf = os.path.join(CACHE, "%d.txt" % rid)
    if os.path.exists(cf):
        return open(cf, encoding="utf-8").read().split("\n")
    tmpmed = os.path.join(EXP, "_d423_media", str(rid))
    os.makedirs(tmpmed, exist_ok=True)
    lines = textkit.extract_text_lines(path, tmpmed, "p%d" % rid)
    if isinstance(lines, tuple):
        lines = lines[0]
    lines = [x if isinstance(x, str) else "".join(str(y) for y in x) for x in lines]
    open(cf, "w", encoding="utf-8").write("\n".join(lines))
    return lines


def find_idx(nlines, anchor):
    a = anchor
    for L in (len(a), len(a) - 6, len(a) - 12, 20, 14):
        if L <= 6:
            break
        key = a[:L]
        for i, ln in enumerate(nlines):
            if key and key in ln:
                return i
    return -1


def back_stem(nlines, idx):
    """从 idx 行往回取，直到上一个题号/大标题"""
    out = []
    i = idx
    total = 0
    while i >= 0 and total < 700:
        ln = nlines[i]
        # 本行内若含题号，截到题号后
        if NUM.match(ln):
            if out:
                break
            nn = NUM.sub("", ln).strip()
            if nn:
                out.insert(0, nn)
                total += len(nn)
            break
        if HEAD.match(ln) and out:
            break
        out.insert(0, ln)
        total += len(ln)
        i -= 1
    return "\n".join(out).strip()


def main():
    apply = "--apply" in sys.argv
    rid_filter = None
    if "--rids" in sys.argv:
        rid_filter = [int(x) for x in sys.argv[sys.argv.index("--rids") + 1].split(",")]

    q = json.load(open(os.path.join(EXP, "题干整段是解析_可重抽队列_20261215.json"), encoding="utf-8"))["src_is_paper"]
    con = sqlite3.connect(DB)
    con.execute("PRAGMA busy_timeout=900000")
    groups = {}
    for it in q:
        if rid_filter and it["rid"] not in rid_filter:
            continue
        groups.setdefault(it["rid"], []).append(it)
    print("待重抽", len(q), "卷", len(groups))
    ok, bad = [], []
    for rid, items in groups.items():
        path = items[0]["path"]
        if not path or not os.path.exists(path):
            for it in items:
                bad.append((it["id"], "src_missing", path))
            continue
        try:
            lines = get_lines(rid, path)
        except Exception as e:
            for it in items:
                bad.append((it["id"], "extract_fail:%s" % e, path))
            continue
        nlines = [norm(x) for x in lines]
        for it in items:
            old = con.execute("select stem from questions where id=?", (it["id"],)).fetchone()[0] or ""
            anchor = norm(old)[:40]
            idx = find_idx(nlines, anchor)
            if idx < 0:
                bad.append((it["id"], "anchor_not_found", anchor[:20]))
                continue
            cand = back_stem(lines, idx)
            cand = MK.split(cand)[0].strip()
            c = norm(cand)
            good = (12 <= len(c) <= 600 and MK.search(cand) is None and c != norm(old)
                    and re.search(r"(？|。|（|\(|如图|求|下列|填空|____|______)", cand))
            if good:
                ok.append((it["id"], rid, it["seq"], old, cand))
            else:
                bad.append((it["id"], "cand_reject", cand[:40]))
    print("可恢复", len(ok), "｜失败", len(bad))
    for x in ok[:8]:
        print("----", x[0], "seq", x[2])
        print("  NEW:", repr(x[4][:140]))
    for x in bad[:6]:
        print("BAD", x)
    json.dump({"ok": ok, "bad": bad}, open(os.path.join(EXP, "重抽题干台账_%s.json" % time.strftime("%Y%m%d_%H%M")), "w", encoding="utf-8"), ensure_ascii=False)
    if apply and ok:
        con.execute("create table if not exists _d423_stem_bak as select id, stem, pickable, txt_bad, txt_reason from questions where 0")
        con.executemany("insert into _d423_stem_bak values (?,?,?,?,?)",
                        [(i, o, con.execute("select pickable from questions where id=?", (i,)).fetchone()[0], 1, '题干整段是解析') for i, r, s, o, n in ok])
        con.executemany("update questions set stem=?, pickable=1, txt_bad=0, txt_reason='' where id=?", [(n, i) for i, r, s, o, n in ok])
        con.commit()
        print("已恢复题干", len(ok))


if __name__ == "__main__":
    main()
