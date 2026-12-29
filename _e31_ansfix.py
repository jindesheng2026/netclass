# -*- coding: utf-8 -*-
"""D424-C：184 处「都像答案」用原卷答案段定夺（库对/沙盒对/都不对/取不到真值）"""
import sqlite3, re, sys, json, csv, os, time
sys.path.insert(0, r"E:\jin\netclass")
import textkit
from _e15_norm import canon

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
CACHE = os.path.join(EXP, "_d423_lines")
CSV = os.path.join(EXP, "答案错位待核清单_20261215.csv")
NUM = re.compile(r"^[（(]?\s*(\d{1,3})\s*[．.、）)]")
HEAD = re.compile(r"^[一二三四五六七八九十]+[、．.]")
A1 = re.compile(r"【答案】\s*(.{1,80})")
A2 = re.compile(r"答案[：:]\s*(.{1,80})")
A3 = re.compile(r"故选[：:]?\s*([A-D])")
A4 = re.compile(r"^\s*([A-D])\s*$")


def load(rid, path):
    cf = os.path.join(CACHE, "%d.txt" % rid)
    if os.path.exists(cf):
        return open(cf, encoding="utf-8").read().split("\n")
    tmp = os.path.join(EXP, "_d423_media", str(rid)); os.makedirs(tmp, exist_ok=True)
    lines = textkit.extract_text_lines(path, tmp, "p%d" % rid)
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


def block(lines, m, seq, limit=800):
    if seq not in m:
        return []
    i = m[seq]; out = []
    j = i
    while j < len(lines) and len("".join(out)) < limit:
        if j > i and (NUM.match(lines[j].strip()) or HEAD.match(lines[j].strip())):
            break
        out.append(lines[j]); j += 1
    return out


def truth(blk):
    for ln in blk:
        for rx in (A1, A2, A3):
            mm = rx.search(ln)
            if mm:
                return mm.group(1).strip()
    for ln in blk:
        mm = A4.match(ln)
        if mm:
            return mm.group(1)
    return None


def main():
    apply = "--apply" in sys.argv
    rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    res = {"库对": [], "沙盒对": [], "都对": [], "都不对": [], "无真值": []}
    for r in rows:
        rid, seq = int(r["卷id"]), int(re.sub(r"\D", "", r["题号"]) or 0)
        lib, box = r["库中答案"], r["沙盒答案"]
        if canon(lib) == canon(box):
            res["都对"].append((rid, seq, lib, box, "写法差异")); continue
        nm, path = con.execute("select name, path from resources where id=?", (rid,)).fetchone()
        if not path or not os.path.exists(path):
            res["无真值"].append((rid, seq, lib, box, "源缺失")); continue
        try:
            lines = load(rid, path)
        except Exception as e:
            res["无真值"].append((rid, seq, lib, box, "抽取失败:%s" % str(e)[:20])); continue
        m = nummap(lines)
        t = truth(block(lines, m, seq))
        if not t:
            res["无真值"].append((rid, seq, lib, box, "原卷无答案标记 seq=%d nummap=%s" % (seq, seq in m))); continue
        tc, lc, bc = canon(t), canon(lib), canon(box)
        tag = "库对" if tc == lc and tc != bc else ("沙盒对" if tc == bc and tc != lc else "都不对")
        res[tag].append((rid, seq, lib, box, t))
    for k, v in res.items():
        print(k, len(v))
    for k in ("沙盒对", "都不对"):
        for x in res[k][:5]:
            print(k, x)
    fp = os.path.join(EXP, "答案差异定夺_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump(res, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply and res["沙盒对"]:
        con.execute("create table if not exists _d424_ans_bak (id integer primary key, answer text)")
        fix = []
        for rid, seq, lib, box, t in res["沙盒对"]:
            row = con.execute("select id from questions where resource_id=? and seq=?", (rid, seq)).fetchone()
            if not row:
                continue
            fix.append((row[0], con.execute("select answer from questions where id=?", (row[0],)).fetchone()[0], box))
        con.executemany("insert or replace into _d424_ans_bak values (?,?)", [(a, b) for a, b, c in fix])
        con.executemany("update questions set answer=? where id=?", [(c, a) for a, b, c in fix])
        con.commit(); print("已按原卷改回沙盒答案", len(fix))


if __name__ == "__main__":
    main()
