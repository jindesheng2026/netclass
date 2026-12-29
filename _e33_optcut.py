# -*- coding: utf-8 -*-
"""D426：题干尾部内嵌 A．B．C．D、options 为空 —— 只切干净单选题，其余不动"""
import sqlite3, re, sys, json, os, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
MK = re.compile(r"([A-D])[．\.](?=\s*[\S])")
SUBQ = re.compile(r"（[1-9]）|\([1-9]\)|①|②|③|选填|小题")
IMGREF = re.compile(r"^【IMG:[^】]+】$")
WMT = re.compile(r"【IMG|学科网|www\.|版权所有|来源|[（(]解析|\.docx?|\.pdf")
ASK = re.compile(r"[（(]\s*[)）]\s*$|？\s*$|的是\s*$|下列|以下|正确的|字母|说法")

DEF = """pickable=1 and (options is null or options in ('[]','')) and stem like '%A．%' and stem like '%B．%' and stem like '%C．%' and stem like '%D．%'"""


def cut(stem):
    for am in [m for m in MK.finditer(stem) if m.group(1) == "A"]:
        if am.start() > 0 and stem[am.start() - 1] not in " \t\n\u3000】）)、，,]":
            continue
        body = stem[am.start():]
        seq, pos = [], 0
        for L in "ABCD":
            m = re.compile(L + r"[．\.]").search(body, pos)
            if not m:
                break
            if m.start() > 0 and body[m.start() - 1] not in " \t\n\u3000":
                break
            seq.append((m.start(), m.end())); pos = m.end()
        if len(seq) < 4:
            continue
        head = stem[:am.start()].strip().rstrip("|").strip()
        if len(head) < 8 or SUBQ.search(head):
            continue
        if seq[3][0] - seq[0][0] > 320:
            continue
        opts = []
        for k, (s, e) in enumerate(seq):
            s2 = e + 1 if e < len(body) and body[e] in " \t" else e
            e2 = seq[k + 1][0] if k + 1 < len(seq) else len(body)
            v = body[s2:e2].strip().strip("。．,，；;| ").strip()
            opts.append(v)
        m = WMT.search(opts[3])
        if m and m.start() > 0:
            opts[3] = opts[3][:m.start()].strip().strip("。．,，；;| ")
        m = re.search(r"（[^）]{1,8}$", opts[3])
        if m:
            opts[3] = opts[3][:m.start()].strip().strip("。．,，；;| ")
        if not all(opts):
            continue
        bad = False
        for o in opts:
            if IMGREF.match(o):
                continue
            if len(o) > 120 or "|" in o:
                bad = True
        if bad:
            continue
        return head, opts
    return None


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB); con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("select id, resource_id, qtype, stem from questions where " + DEF).fetchall()
    print("候选", len(rows))
    ok, noask, bad = [], [], []
    for qid, rid, qt, stem in rows:
        r = cut(stem)
        if not r:
            bad.append((qid, rid, qt, stem[:70])); continue
        (ok if r[0] and ASK.search(r[0][-16:]) else noask).append((qid, rid, qt, r[0], r[1], stem[:70]))
    print("干净可切", len(ok), "｜可切但题干无提问落点", len(noask), "｜切不出", len(bad))
    for o in ok[:8]:
        print("OK", o[0], o[2], "题头:", o[3][-24:], "| 选项:", [x[:16] for x in o[4]])
    fp = os.path.join(EXP, "选项未切分_处置_%s.json" % time.strftime("%Y%m%d_%H%M%S"))
    json.dump({"ok": ok, "noask": noask, "bad": bad}, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("台账", fp)
    if apply:
        con.execute("create table if not exists _d426_opt_bak (id integer primary key, stem text, options text, qtype text)")
        bak = []
        for qid, rid, qt, ns, no, old in ok:
            r = con.execute("select stem, options, qtype from questions where id=?", (qid,)).fetchone()
            bak.append((qid, r[0], r[1], r[2]))
        con.executemany("insert or replace into _d426_opt_bak values (?,?,?,?)", bak)
        con.executemany("update questions set stem=?, options=?, qtype='choice' where id=?",
                        [(ns, json.dumps(no, ensure_ascii=False), qid) for qid, rid, qt, ns, no, old in ok])
        con.commit(); print("已切选项", len(ok))


if __name__ == "__main__":
    main()
