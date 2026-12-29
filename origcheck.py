# -*- coding: utf-8 -*-
"""origcheck.py —— 解析后与原卷对照（老师口径「解析完必须跟原卷查差异」的代码化）

原理：原卷里每道题都有题号，题库里每道题也有题干。把原卷按题号切成题块，
再逐题判「题面是不是真的在这张卷子上」。**判据（2026-12-14 升级）**：
汉字串命中（长度 ≥4 的连续汉字片段 ≥60% 是原卷某题块的子串，或任一片 ≥8 字命中）
→ 题号锚定（题库 seq 即卷面题号，取该题块比对）
→ 数字串命中（纯公式题：题干里 ≥3 字符的数字/符号串半数出现在原卷）
→ 邻居一致性（卡在两张已确认题中间、题号严格相邻）
任一层成立即算对上。旧的「汉字集合覆盖率」已废弃：它对纯公式/纯图题一律给 0，
曾把 13,436 道好题误判出池（详见《解析规则.md》§97）。

三条纪律（都来自踩坑）：
  1. 卷面题号必须行首 + 点号后不是数字（`1．5÷0.3` 是算式不是题号，D246 同坑）。
  2. 同一题号只认第一次出现：答案区的「1．」不能覆盖题目区的「1．」。
  3. 卷面切不出题号（讲义、答案汇编、无编号资料）→ 返回 `noblocks`，一律不判，
     宁可放过也不误杀。
  4. 题干尾部吞了下一题（next 题块开头 12 字出现在本题干里）→ 单独判 tail_leak，
     由上层转 stem_next_q 去截断，不算「对不上」。

用法：
  python origcheck.py --rid 17501            单卷对照，打印每题的覆盖率
  python origcheck.py --sample 100           抽 100 卷看整体误判率（只读不写）
"""
import argparse
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "app.db")

MARK = re.compile(r"^(\d{1,3})\s*[．.、]\s*(?=[^\d])")
CJK = re.compile(r"[\u4e00-\u9fa5]")
PAGENO = re.compile(r"^\s*第\s*\d+\s*页|^\s*共\s*\d+\s*页|^\s*\d+\s*/\s*\d+\s*$")

MINCOV = 0.60          # 单题判「对不上」的阈值（与 gate_paper 同一口径）
MIN_PAPER_RATIO = 0.60  # 整卷可对上题占比低于此值 → 整卷 unverified


def cjiset(s):
    return set(CJK.findall(s or ""))


def paper_blocks(lines):
    """把原卷文本行按题号切块，返回 {题号: {'text': ...}}"""
    blocks = {}
    cur, buf = None, []

    def flush():
        if cur is not None and buf:
            blocks.setdefault(cur, {"text": "".join(buf)})

    for raw in lines:
        t = (raw or "").strip()
        if not t or PAGENO.match(t):
            continue
        m = MARK.match(t)
        if m:
            flush()
            cur, buf = int(m.group(1)), [t]
            continue
        if cur is not None:
            if len(buf) < 400:          # 单题块上限，防一题吞整页
                buf.append(t)
    flush()
    return blocks


def align_lines(lines, questions):
    """返回 (pairs, verdict)。pairs = [(seq, 卷面题号 or None, 覆盖率)]

    判据已升级为「汉字串命中 + 题号锚定 + 邻居一致性」（见 origmatch.py）：
    旧的「汉字集合覆盖率」对纯公式/纯图题一律给 0，把 13,436 道好题误判出池。
    现在任一层成立即算对上，cov 只作为 1.0/0.0 的得分沿用旧接口。
    """
    import origmatch as om
    blocks = paper_blocks(lines)
    if len(blocks) < 3:
        return [], "noblocks"
    full = om.norm(''.join((l or '') for l in lines))
    verdict = {}
    for q in questions:
        v, _a, _n = om.judge(q, blocks, full)
        verdict[q.get('id') or id(q)] = (v, _a, _n, q.get('seq'))
    # 邻居一致性：卡在两张已确认题中间、题号严格相邻的，也算对上
    proxy = [{'id': q.get('id') or id(q), 'seq': q.get('seq')} for q in questions]
    for k, t in om.fill_by_neighbor(proxy, verdict).items():
        verdict[k] = (t[0], t[1], t[2], verdict[k][3])

    out = []
    for q in questions:
        k = q.get('id') or id(q)
        v = verdict.get(k, ('miss', '', ''))
        seq_n = q.get('seq')
        out.append((seq_n, seq_n if v[0] == 'ok' else None, 1.0 if v[0] == 'ok' else 0.0))
    out.sort(key=lambda z: (z[0] is None, z[0]))
    ok = sum(1 for _s, _n, c in out if c >= MINCOV)
    ratio = ok / max(1, len(out))
    if ratio < MIN_PAPER_RATIO:
        return out, "fail"
    if any(c < MINCOV for _s, _n, c in out):
        return out, "few_bad"
    return out, "ok"


def check_file(path, qs, subsup=False):
    """读原卷 → 对照。返回 (pairs, verdict)；读不了返回 ([], 'no_file')"""
    if not path or not os.path.exists(path):
        return [], "no_file"
    try:
        import textkit
        lines, _imgs = textkit.extract_text_lines(path, None, "chk", subsup=subsup)
    except Exception as e:
        print("[orig] 读原卷失败 %s：%s" % (os.path.basename(path), e))
        return [], "read_err"
    return align_lines(lines, qs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rid", type=int)
    ap.add_argument("--sample", type=int, default=0)
    a = ap.parse_args()

    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row

    def run(rid, show=False):
        r = con.execute("SELECT path,name,ext,subject FROM resources WHERE id=?", (rid,)).fetchone()
        if not r or not r["path"]:
            return None
        qs = [dict(x) for x in con.execute(
            "SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,))]
        if not qs:
            return None
        subsup = any(k in (r["subject"] or "") for k in ("化学", "科学", "物理"))
        pairs, verdict = check_file(r["path"], qs, subsup=subsup)
        bad = [p for p in pairs if p[2] < MINCOV]
        if show:
            print("卷%d %s  verdict=%s  题 %d  对上 %d  对不上 %d"
                  % (rid, (r["name"] or "")[:40], verdict, len(pairs), len(pairs) - len(bad), len(bad)))
            for seq, n, cov in pairs[:80]:
                flag = "✗" if cov < MINCOV else " "
                print("  %s seq=%-4s 卷面=%-4s cov=%.2f" % (flag, seq, n, cov))
        return verdict, len(pairs), len(bad), (r["name"] or "")

    if a.rid:
        run(a.rid, show=True)
        return

    if a.sample:
        rows = con.execute("""SELECT id FROM resources
                              WHERE ext IN ('.pdf','.docx','.doc') AND question_count>=5
                              ORDER BY id DESC LIMIT ?""", (a.sample,)).fetchall()
        cnt = {}
        for r in rows:
            try:
                res = run(r["id"])
            except Exception as e:
                print("  卷%d 异常 %s" % (r["id"], e))
                continue
            if not res:
                continue
            verdict = res[0]
            cnt[verdict] = cnt.get(verdict, 0) + 1
            if verdict in ("fail", "few_bad"):
                print("  %-10s 卷%-7d 题%3d 对不上%3d  %s" % (verdict, r["id"], res[1], res[2], res[3][:36]))
        print("抽样 %d 卷：%s" % (len(rows), cnt))


if __name__ == "__main__":
    main()
