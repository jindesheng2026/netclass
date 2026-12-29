# -*- coding: utf-8 -*-
u"""【已并入主干】本脚本逻辑已搬进 qa.close_gate，保留仅作历史对照。

新入口：python qa.py --close [--apply] [--ledger 路径]
       入库时 ingest.py 调 qa.apply(..., close=True) 自动对该卷闭环。

存量闸门闭环：把「已判 block、却仍在池」的题统一出池。

只出「题面确实不可用」的类型，不碰缺答案/未核对类（那是只看不出的口径）：
  出池   stem_next_q（题干吞下一题，sev1+sev2）、empty_stem、ans_is_stem、ans_paper、
         relic_stem、issue_r01_frag（公式碎片）、dup_in_bank（同题重复）、same_src(sev1)
  不动   answer_nulled / answer_missing / orig_unverified / answer_trimmed /
         missing_script / issue_r15_multians / stem_long / mix_opt / footer / *_d264

每条先按现行判据复算一次（flag 可能过期），仍命中才出池。

用法：python _gate_close.py [--apply]
"""
import argparse
import csv
import sqlite3
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"E:\jin\netclass")
import qa

DB = r"E:\jin\netclass\data\app.db"
LEDGER = r"E:\jin\netclass\data\export\闸门闭环出池清单_20261212.csv"

# 结构化判据（qa.check_q 可复算）
RECHECK = {'stem_next_q', 'empty_stem', 'ans_is_stem', 'ans_paper', 'relic_stem'}
# 扫描型判据（SQL/专用扫描产出，不复算）
TRUST = {'issue_r01_frag', 'dup_in_bank', 'same_src'}
KEEP = {'answer_nulled', 'answer_missing', 'orig_unverified', 'answer_trimmed',
        'missing_script', 'issue_r15_multians', 'stem_long', 'mix_opt', 'footer',
        'answer_empty_bracket', 'stem_tail_open', 'issue_r06_block', 'issue_r07_block',
        'd264_reparse', 'answer_filled_d264', 'answer_rejected_d264', 'img_missing',
        'issue_r15_ans', 'issue_r09_stem_onlyopt'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    cand = {}
    for r in conn.execute("""SELECT f.qid, f.flag, f.sev, f.detail, q.stem, q.qtype,
                                    q.options, q.answer, q.analysis, q.resource_id,
                                    (SELECT subject FROM resources WHERE id=q.resource_id) subj
                             FROM quality_flags f JOIN questions q ON q.id=f.qid
                             WHERE f.active=1 AND q.pickable=1
                               AND f.flag IN ('stem_next_q','empty_stem','ans_is_stem','ans_paper',
                                              'relic_stem','issue_r01_frag','dup_in_bank','same_src')
                             ORDER BY f.qid"""):
        cand.setdefault(r['qid'], (r, []))[1].append((r['flag'], r['sev']))

    ok = []
    dropped = 0
    for qid, (r, flags) in cand.items():
        q = {'id': r['qid'], 'resource_id': r['resource_id'], 'qtype': r['qtype'],
             'stem': r['stem'], 'options': r['options'], 'answer': r['answer'],
             'analysis': r['analysis'], '_subject': r['subj'] or ''}
        keep_flag = None
        for flag, sev in flags:
            if flag in RECHECK:
                hits = [f[0] for f in qa.check_q(q)]
                if flag in hits:
                    keep_flag = flag
                    break
            elif flag in TRUST and sev == 1:
                keep_flag = flag
                break
        if keep_flag:
            ok.append((qid, r['resource_id'], keep_flag, sev, r['stem'] or ''))
        else:
            dropped += 1

    print(u"候选 %d 题；复算后应出池 %d，判据已过期跳过 %d" % (len(cand), len(ok), dropped))
    import collections
    print(u"按类型：", dict(collections.Counter(x[2] for x in ok)))

    with open(LEDGER, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u"题ID", u"卷ID", u"命中类型", u"题干"])
        for qid, rid, flag, sev, stem in ok:
            w.writerow([qid, rid, flag, stem[:160].replace('\n', ' ')])
    print(u"清单 -> %s" % LEDGER)

    if not a.apply:
        print(u"（dry run）")
        return
    at = time.strftime('%Y-%m-%d %H:%M:%S')
    conn.execute("CREATE TABLE IF NOT EXISTS _gate_close_bak(qid INTEGER PRIMARY KEY, rid INTEGER,"
                 " flag TEXT, old_pickable INTEGER, at TEXT)")
    conn.executemany("INSERT OR REPLACE INTO _gate_close_bak VALUES(?,?,?,1,?)",
                     [(qid, rid, flag, at) for qid, rid, flag, sev, stem in ok])
    n = 0
    for qid, rid, flag, sev, stem in ok:
        conn.execute("UPDATE questions SET pickable=0 WHERE id=?", (qid,))
        n += 1
    conn.commit()
    print(u"已出池 %d 题；在池剩 %d" % (n, conn.execute(
        "SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]))


def _has_col(conn, table, col):
    return any(r[1] == col for r in conn.execute("PRAGMA table_info(%s)" % table))


if __name__ == '__main__':
    main()
