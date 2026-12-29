# -*- coding: utf-8 -*-
"""欠切扫描 v2（多进程）：题数 1-5 的卷，抽正文数题号；对疑似欠切的卷直接跑 parse_lines，
再看重解出来的题是不是「真题」（不是「解：」「证明：」「（1）」「【详解】」这类解答残片）。
输出 data\export\欠切_扫描.csv
"""
import sqlite3, sys, os, re, csv, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines
import parser as P
from multiprocessing import Pool

TOP = re.compile(r'^\s*(\d{1,3})\s*[.．、]\s*(.*)$')
BAD_HEAD = re.compile(r'^\s*(【(解|解答|详解|分析|点睛|答案)】|解[：:]|证明[：:]|答[：:]|（\s*[1１]\s*）|\(\s*1\s*\)|分\s*析[：:]|点\s*评[：:])')
QHINT = re.compile(r'（\s*）|\(\s*\)|________|下列|如图|如图\s*\d|求|计算|解方程|化简|判断|选择|填空|解答|说法|正确的是|错误的是')


def work(args):
    rid, path, subject, q = args
    try:
        lines, _ = extract_text_lines(path, media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception as e:
        return (rid, 0, 0, 0, 0, 0, 0, "readfail")
    nums, maxnum, stem = 0, 0, 0
    for ln in lines:
        s = (ln or "").strip()
        if not s:
            continue
        m = TOP.match(s)
        if m:
            n = int(m.group(1))
            body = m.group(2).strip()
            if n <= 200:
                nums += 1
                if n > maxnum:
                    maxnum = n
                if len(body) >= 12:
                    stem += 1
    if not (maxnum >= 8 and maxnum >= 2 * q and stem >= 5):
        return (rid, nums, maxnum, stem, 0, 0, 0, "ok")
    try:
        cl = P.clean_lines(lines)
        qs = P.parse_lines(cl, subject=subject or "")
    except Exception:
        return (rid, nums, maxnum, stem, 0, 0, 0, "parse_err")
    nq = len(qs)
    bad = sum(1 for x in qs if BAD_HEAD.match((x.get("stem") or "").strip()))
    good = sum(1 for x in qs if not BAD_HEAD.match((x.get("stem") or "").strip())
               and len((x.get("stem") or "").strip()) >= 10
               and QHINT.search((x.get("stem") or "")[:200]))
    if good >= 6 and good >= 0.5 * maxnum:
        v = "reparse_ok"
    elif nq and bad >= nq * 0.7:
        v = "answerfile"
    else:
        v = "unclear"
    return (rid, nums, maxnum, stem, nq, good, bad, v)


def main():
    lo = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 1
    hi = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 5
    outpath = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else r"data\export\欠切_扫描.csv"
    c = sqlite3.connect(r"data\app.db")
    c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT id,name,path,subject,question_count,answer_count,parse_status FROM resources
      WHERE parse_status IN ('parsed','noanswer') AND question_count BETWEEN ? AND ? ORDER BY id""",
                     (lo, hi)).fetchall()
    print("候选:", len(rows), "区间", lo, "-", hi, flush=True)
    tasks = [(r["id"], r["path"], r["subject"], r["question_count"]) for r in rows]
    meta = {r["id"]: r for r in rows}
    out = open(outpath, "w", encoding="utf-8-sig", newline="")
    w = csv.writer(out)
    w.writerow(["rid", "name", "subject", "q", "a", "status", "nums", "maxnum", "stemlines",
                "re_q", "re_good", "re_bad", "est_gain", "verdict"])
    t0 = time.time()
    cnt = {}
    with Pool(6) as pool:
        for i, res in enumerate(pool.imap_unordered(work, tasks, chunksize=8), 1):
            rid, nums, maxnum, stem, nq, good, bad, v = res
            m = meta[rid]
            gain = max(0, good - m["question_count"]) if v == "reparse_ok" else 0
            cnt[v] = cnt.get(v, 0) + 1
            w.writerow([rid, (m["name"] or "")[:60], m["subject"], m["question_count"], m["answer_count"],
                        m["parse_status"], nums, maxnum, stem, nq, good, bad, gain, v])
            if i % 500 == 0:
                print("  %d/%d %.0fs %s" % (i, len(tasks), time.time() - t0, cnt), flush=True)
                out.flush()
    out.close()
    print("完成", cnt, "耗时 %.0fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
