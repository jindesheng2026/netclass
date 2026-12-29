# -*- coding: utf-8 -*-
"""qc_fix.py —— 统一质检处置执行器（批量 SQL 版，全部带备份）

用法：
  python qc_fix.py --dry
  python qc_fix.py --group B --apply
  python qc_fix.py --code S05 --apply
"""
import sys, os, re, json, csv, argparse, collections
sys.path.insert(0, r"E:\jin\netclass")
import db, qc_rules

OUT = r"E:\jin\netclass\data\export"
ap = argparse.ArgumentParser()
ap.add_argument("--code", default="")
ap.add_argument("--group", default="")
ap.add_argument("--apply", action="store_true")
ap.add_argument("--dry", action="store_true")
A = ap.parse_args()
APPLY = A.apply and not A.dry

# ---------------------------------------------------------------- 单字段修（auto 族）

def _trim_tail(st, pat, minratio=0.55):
    m = pat.search(st)
    if not m:
        return None
    new = (st[:m.start()] + st[m.end():]).strip()
    if len(new) < max(8, len(st) * minratio):
        return None
    return new

def fix_T01(q, ctx):
    st = q["stem"] or ""
    new = st
    for p in qc_rules.FOOT_PATTERNS:
        new = p.sub("", new)
    new = re.sub(r"\n{2,}", "\n", new).strip()
    return ("stem", new) if new != st and len(new) >= 8 else None

def fix_T02(q, ctx):
    st = q["stem"] or ""
    nm = (ctx.get("vname") or "").replace(" ", "")
    if len(nm) < 6:
        return None
    tail = st[-60:]
    idx = tail.find(nm[-12:]) if len(nm) >= 12 else tail.find(nm)
    if idx < 0:
        return None
    cut = len(st) - 60 + idx
    while cut > 0 and st[cut - 1] in " \n．.、（）()":
        cut -= 1
    new = st[:cut].strip()
    return ("stem", new) if len(new) >= max(8, len(st) * 0.5) else None

def fix_T03(q, ctx):
    st = q["stem"] or ""
    new = re.sub(r"\n{2,}", "\n", qc_rules.WM_RE.sub("", st)).strip()
    return ("stem", new) if new != st and len(new) >= 8 else None

def fix_T04(q, ctx):
    st = q["stem"] or ""
    new = qc_rules.SECT_TAIL_RE.sub("", st).strip()
    return ("stem", new) if new != st and len(new) >= 8 else None

def fix_T05(q, ctx):
    st = q["stem"] or ""
    m = qc_rules.LEAK_RE.search(st)
    if not m or m.start() < 10:
        return None
    new = st[:m.start()].strip()
    return ("stem", new) if len(new) >= max(10, len(st) * 0.3) else None

def fix_T07(q, ctx):
    an = q["analysis"] or ""
    for m in qc_rules.NEXTQ_RE.finditer(an):
        if m.start() >= 30:
            new = an[:m.start()].strip()
            if len(new) >= 30:
                return ("analysis", new)
    return None

def fix_T08(q, ctx):
    return ("answer", "") if len((q["answer"] or "").strip()) >= 8 else None

def fix_T09(q, ctx):
    a = q["answer"] or ""
    new = re.sub(r"\s*第[一二三四五六七八九十]+[、章节][^\n]{0,20}$", "", a).strip()
    new = re.sub(r"\s*\n[一二三四五六七八九十]+、[^\n]{0,20}$", "", new).strip()
    return ("answer", new) if new != a else None

def fix_T11(q, ctx):
    st = q["stem"] or ""
    m = qc_rules.IMGBAD_RE.search(st)
    if not m:
        return None
    i = m.start() + len("【IMG:")
    j = st.find("\n", i)
    seg = st[i: j if j > 0 else len(st)].strip()
    if not seg or " " in seg:
        return None
    return ("stem", st[:i] + seg + "】" + st[i + len(seg):])

def fix_T12(q, ctx):
    st = q["stem"] or ""
    new = qc_rules.SLASH_RE.sub("", st)
    return ("stem", new) if new != st else None

def fix_T13(q, ctx):
    st = q["stem"] or ""
    new = qc_rules.CEDILLA_RE.sub("", st)
    return ("stem", new) if new != st else None

_SUBMAP = {chr(0x2080 + i): "^" + str(i) for i in range(10)}

def fix_T14(q, ctx):
    st = q["stem"] or ""
    new = st.translate(str.maketrans(_SUBMAP))
    return ("stem", new) if new != st else None

_SUPMAP = {chr(0x2070 + i): str(i) for i in range(10)}
_SUPMAP.update({"⁻": "-", "⁺": "+"})

def fix_T15(q, ctx):
    st = q["stem"] or ""
    def rep(m):
        e = m.group(1).lstrip("^")
        e2 = "".join(_SUPMAP.get(c, c) for c in e)
        return "×10" + e2
    new = qc_rules.SCI_RE.sub(rep, st)
    return ("stem", new) if new != st else None

def fix_T17(q, ctx):
    o = qc_rules._opts(q)
    new = [qc_rules.OPT_PREFIX_RE.sub("", x or "") for x in o]
    if new != o:
        return ("options", json.dumps(new, ensure_ascii=False))
    return None

_SOLMARK = re.compile(r"\n\s*(【解析】|【详解】|【分析】|【点评】|解题思路|【思路点拨】|解[：:]|证明[：:])")

def fix_S10(q, ctx):
    st = q["stem"] or ""
    if len(st) <= 180:
        return None
    m = _SOLMARK.search(st)
    if not m or m.start() < 20:
        return None
    new = st[:m.start()].strip()
    return ("stem", new) if len(new) >= 20 else None

FIXERS = {"T01": fix_T01, "T02": fix_T02, "T03": fix_T03, "T04": fix_T04, "T05": fix_T05,
          "T07": fix_T07, "T08": fix_T08, "T09": fix_T09, "T11": fix_T11, "T12": fix_T12,
          "T13": fix_T13, "T14": fix_T14, "T15": fix_T15, "T17": fix_T17, "S10": fix_S10}
# 以 qc_rules 为准（两份实现同步时易漂移，ingest 闸门只认 qc_rules）
FIXERS.update(qc_rules.FIXERS)
OUT_RULES = {"T06", "T10", "T18", "S01", "S02", "S03", "S05", "S08", "S06", "M02"}
TYPE_RULES = {"S04": "choice", "S09": "solve"}

# ---------------------------------------------------------------- 读明细
p_csv = os.path.join(OUT, "qc_scan_full.csv")
if not os.path.exists(p_csv):
    print("缺 qc_scan_full.csv，先跑 qc_scan.py --all"); sys.exit(1)

buckets = collections.defaultdict(list)
with open(p_csv, encoding="utf-8-sig") as f:
    r = csv.reader(f); next(r, None)
    for row in r:
        if len(row) >= 8:
            buckets[row[0]].append(int(row[2]))

print("扫描明细族：", {k: len(v) for k, v in sorted(buckets.items())})

codes = sorted(buckets)
if A.code:
    codes = [A.code] if A.code in buckets else []
elif A.group:
    codes = [c for c in codes if qc_rules.by_code[c][2] == A.group]
print("本次处理族：", codes)

with db.db() as conn:
    c = conn.cursor()
    c.execute("PRAGMA busy_timeout=900000")
    # 命中 id 落临时表
    c.execute("drop table if exists temp._hits")
    c.execute("create temp table _hits(code text, qid int)")
    bulk = []
    for code in codes:
        bulk += [(code, q) for q in buckets[code]]
    c.executemany("insert into _hits(code,qid) values(?,?)", bulk)
    print("命中 id", len(bulk))

    # S05 只取副本：一次性取命中行，内存分组
    s05_dups = []
    if "S05" in codes:
        ids0 = buckets["S05"]
        rows0 = []
        for k in range(0, len(ids0), 400):
            chunk = ids0[k:k + 400]
            rows0 += c.execute("select id,resource_id,stem,options,coalesce(answer,'') from questions "
                               "where id in (%s) and pickable=1" % ",".join(map(str, chunk))).fetchall()
        groups = {}
        for r0 in rows0:
            groups.setdefault((r0[1], r0[2], r0[3], r0[4]), []).append(r0[0])
        for key, g in groups.items():
            g.sort()
            s05_dups += g[1:]
        print("S05 副本（待出池）", len(s05_dups))

    total = collections.Counter()
    for code in codes:
        name, kind = qc_rules.by_code[code][1], qc_rules.by_code[code][4]
        if kind == "out":
            ids = s05_dups if code == "S05" else buckets[code]
            if not ids:
                print("%-4s out   0" % code); continue
            if APPLY:
                c.execute("drop table if exists _qc_%s_bak" % code)
                c.execute("create table _qc_%s_bak as select * from questions where 0" % code)
                c.execute("insert into _qc_%s_bak select * from questions where id in (%s)"
                          % (code, ",".join(map(str, ids))))
                c.execute("update questions set pickable=0, txt_bad=1, txt_reason=? where id in (%s)"
                          % ",".join(map(str, ids)), ("统一质检 %s：%s" % (code, name),))
            total[code] = len(ids)
            print("%-4s out   %d  %s" % (code, len(ids), name))
        elif kind == "type":
            ids = buckets[code]
            nt = TYPE_RULES[code]
            if APPLY and ids:
                if code == "S04":
                    c.execute("update questions set qtype=? where id in (%s)" % ",".join(map(str, ids)), (nt,))
                else:
                    c.execute("update questions set qtype=? where id in (%s)" % ",".join(map(str, ids)), (nt,))
            total[code] = len(ids)
            print("%-4s type  %d  %s → %s" % (code, len(ids), name, nt))
        else:   # auto
            done = 0
            bak = []
            for qid in buckets[code]:
                row = c.execute("select id,stem,options,answer,analysis from questions where id=?", (qid,)).fetchone()
                if not row:
                    continue
                q = {"id": row[0], "stem": row[1], "options": row[2], "answer": row[3], "analysis": row[4]}
                res = FIXERS[code](q, {}) if code in FIXERS else None
                if not res:
                    continue
                field, val = res
                q2 = dict(q); q2[field] = val
                if any(h[0] == code for h in qc_rules.judge_all(q2, {})):
                    continue
                done += 1
                bak.append(row)
                if APPLY:
                    c.execute("update questions set %s=? where id=?" % field, (val, qid))
            if APPLY and bak:
                c.execute("drop table if exists _qc_%s_bak" % code)
                c.execute("create table _qc_%s_bak as select * from questions where 0" % code)
                for row in bak:
                    c.execute("insert into _qc_%s_bak(id,stem,options,answer,analysis) values(?,?,?,?,?)" % code,
                              (row[0], row[1], row[2], row[3], row[4]))
            total[code] = done
            print("%-4s auto  %d  %s" % (code, done, name))
    if APPLY:
        conn.commit()
    print("\n%s：合计改动 %d 行" % ("已写库" if APPLY else "[dry] 未写库", sum(total.values())))

