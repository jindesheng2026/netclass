# -*- coding: utf-8 -*-
"""D505 E桶：题干/解析尾行混入大题行、栏目标题。
只读 dry：复判末行 -> 生成截尾前后对照，不写库。
安全闸：截后主体非空、题干仍完整；analysis 截尾不影响答案。
"""
import csv, re, sqlite3, sys, os

DB = r"E:\jin\netclass\data\app.db"
LEDGER = r"E:\jin\netclass\data\export\d505_eqvar_20261217_2004.csv"
OUT = r"E:\jin\netclass\data\export\d505_e_tail_fix_dry.csv"

BIGHEAD = re.compile(r"^\s*[一二三四五六七八九十]+、\s*[^\n]{0,20}(填空|计算|解答|选择|实验|探究|应用|连线|综合|作图|专题|证明|判断|阅读|简答|推导|应用题)")
SCORE = re.compile(r"[（(]\s*本题满分\s*\d+\s*分\s*[）)]")
TTYPE = re.compile(r"【\s*题型\s*\d*\s*】|【\s*考点[^】]*】|【\s*知识点[^】]*】")
ANSPT = re.compile(r"^[（(]\s*\d+\s*[）).、]")
FLAT = re.compile(r"\s")


def is_bad_tail(line):
    """末行是否混入大题行/标题。"""
    if not line or ANSPT.match(line):
        return None
    if BIGHEAD.match(line) or SCORE.search(line):
        return "大题行"
    if TTYPE.search(line) and len(line) <= 26:
        return "栏目标题"
    return None


def tail_lines(txt):
    return [l for l in (txt or "").split("\n") if l.strip()]


def main(apply=False):
    qids = []
    with open(LEDGER, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["bucket"] == "E" and r["pool"] == "1":
                qids.append(int(r["qid"]))
    qids = sorted(set(qids))
    print("台账在池 E 候选", len(qids))

    con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
    con.row_factory = sqlite3.Row
    rows = []
    chunks = [qids[i:i+900] for i in range(0, len(qids), 900)]
    for ch in chunks:
        ph = ",".join("?" * len(ch))
        cur = con.execute(
            f"SELECT q.id,q.resource_id,q.qtype,q.stem,q.options,q.answer,q.analysis,r.subject "
            f"FROM questions q LEFT JOIN resources r ON q.resource_id=r.id "
            f"WHERE q.id IN ({ph})", ch)
        for r in cur:
            rows.append(dict(r))
    con.close()
    print("库内读回", len(rows))

    ok, drop_stem, drop_anl, unsafe = [], [], [], []
    for r in rows:
        stem, anl, ans = r["stem"] or "", r["analysis"] or "", (r["answer"] or "").strip()
        sl, al = tail_lines(stem), tail_lines(anl)
        s_hit = a_hit = None
        if sl:
            s_hit = is_bad_tail(sl[-1].strip())
        if al:
            a_hit = is_bad_tail(al[-1].strip())
        if not (s_hit or a_hit):
            continue

        stem_after, anl_after = stem, anl
        note = []
        # analysis 截尾
        if a_hit:
            keep = al[:-1]
            new_anl = "\n".join(keep)
            if len(FLAT.sub("", new_anl)) >= 4:
                anl_after = new_anl
                note.append(f"anl截尾[{a_hit}]:{al[-1].strip()[:18]}")
            else:
                unsafe.append((r["id"], "analysis截后为空"))
                continue
        # stem 截尾
        if s_hit:
            keep = sl[:-1]
            new_stem = "\n".join(keep)
            new_stem_plain = re.sub(r"【IMG[^】]*】", "", new_stem)
            letters = len(re.findall(r"[一-鿿A-Za-z0-9]", new_stem_plain))
            if len(FLAT.sub("", new_stem)) >= 12 and letters >= 8:
                stem_after = new_stem
                note.append(f"stem截尾[{s_hit}]:{sl[-1].strip()[:18]}")
            else:
                unsafe.append((r["id"], "stem截后主体为图/符号碎片"))
                continue
        if not ans:
            unsafe.append((r["id"], "无答案"))
            continue
        ok.append({
            "qid": r["id"], "rid": r["resource_id"], "qtype": r["qtype"],
            "subject": r["subject"], "fix": "; ".join(note),
            "stem_after": stem_after[:300], "anl_after": anl_after[:200],
        })

    print("可修候选", len(ok), "| unsafe", len(unsafe))
    if ok:
        with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(ok[0].keys()))
            w.writeheader(); w.writerows(ok)
        print("台账", OUT)
    for u in unsafe[:10]:
        print("  unsafe", u)


if __name__ == "__main__":
    main("--apply" in sys.argv)
