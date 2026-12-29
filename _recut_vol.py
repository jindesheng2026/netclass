# -*- coding: utf-8 -*-
u"""FFFD 卷整卷重切：旧切分与新抽整体错位，stem 逐题回写对不上（骨架比 0.5）。

做法：按 seq 位置整卷重建 —— 保留题 id，把新切分的 题面/选项/答案/题型 一起换掉，
使卷内「题号—题干—选项—答案」重新同源一致。宁缺勿错，整卷校验不过就跳过。

校验：
  1. 新题无 U+FFFD、stem 非空且 ≥4 字
  2. 新题数 ≥ 旧题数 * 0.90
  3. 新卷有答案题数 ≥ 旧卷有答案题数 * 0.80
  4.（可选）--min-gain 要求整卷新增上下标/字数不为负

用法：
  python _recut_vol.py --file data\\export\\_fffd_vols.txt --preview 5
  python _recut_vol.py --file data\\export\\_fffd_vols.txt --apply
"""
import argparse
import difflib
import json
import os
import re
import sqlite3
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"E:\jin\netclass")

DB = r"E:\jin\netclass\data\app.db"
FFFD = chr(65533)


def frag(s):
    """平均 token 长度：公式被拆散后单字符 token 变多，均值下降。"""
    toks = [t for t in re.split(u'\\s+', (s or '').strip()) if t]
    return sum(len(t) for t in toks) / max(1, len(toks))


def nans(qs):
    return sum(1 for q in qs if (q.get('answer') or '').strip() not in ('', '[]'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', required=True)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--preview', type=int, default=0)
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()

    import parser
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    ids = [int(x) for x in open(a.file).read().split() if x.strip()]
    if a.limit:
        ids = ids[:a.limit]

    stat = {'vol': 0, 'ok': 0, 'skip': 0, 'row': 0, 'fail': 0}
    bak = []
    for rid in ids:
        stat['vol'] += 1
        r = conn.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
        if not r:
            stat['fail'] += 1
            continue
        old = [dict(x) for x in conn.execute(
            "SELECT id, seq, qtype, stem, options, answer, analysis FROM questions "
            "WHERE resource_id=? ORDER BY seq, id", (rid,)).fetchall()]
        try:
            res = parser.parse_resource(dict(r))
            new = res[1] or []
        except Exception as e:
            print(u"S %s 重抽异常 %s" % (rid, e))
            stat['fail'] += 1
            continue

        new.sort(key=lambda q: (q.get('seq') or 0))
        # ---- 校验 ----
        if not new:
            stat['skip'] += 1
            continue
        bad = [q for q in new if FFFD in (q.get('stem') or '') or len((q.get('stem') or '').strip()) < 4]
        if bad:
            print(u"S %s 新题仍有 %d 题残留 FFFD/空题干" % (rid, len(bad)))
            stat['skip'] += 1
            continue
        if len(new) < len(old) * 0.90:
            print(u"S %s 新题 %d < 旧题 %d*0.9" % (rid, len(new), len(old)))
            stat['skip'] += 1
            continue
        if nans(new) < nans(old) * 0.80:
            print(u"S %s 有答案 %d < 旧 %d*0.8" % (rid, nans(new), nans(old)))
            stat['skip'] += 1
            continue

        k = min(len(old), len(new))
        worse = sum(1 for i in range(k)
                    if frag((new[i].get('stem') or '')) < frag(old[i]['stem']) * 0.90)
        stat.setdefault('worse', 0)
        stat['worse'] += worse
        for i in range(k):
            o, n = old[i], new[i]
            nstem = (n.get('stem') or '').strip()
            nopt = n.get('options')
            if isinstance(nopt, (list, dict)):
                nopt = json.dumps(nopt, ensure_ascii=False)
            nopt = nopt or '[]'
            bak.append((o['id'], rid, o['qtype'], o['stem'], o['options'], o['answer'],
                        n.get('qtype') or o['qtype'], nstem, nopt, (n.get('answer') or '')))
        stat['ok'] += 1
        stat['row'] += k
        if a.preview and stat['ok'] <= a.preview:
            print(u"--- 卷 %s（旧 %d 题 / 新 %d 题，重建 %d）" % (rid, len(old), len(new), k))
            for i in range(min(4, k)):
                rr = difflib.SequenceMatcher(None, old[i]['stem'] or '', (new[i].get('stem') or '')).ratio()
                print(u"  #%d 旧: %s" % (i + 1, (old[i]['stem'] or '')[:64].replace('\n', ' ')))
                print(u"     新: %s   [骨架比 %.2f]" % ((new[i].get('stem') or '')[:64].replace('\n', ' '), rr))

    print(u"== 卷%d 可重建%d 跳过%d 失败%d 行%d 明显变差%d ==" %
          (stat['vol'], stat['ok'], stat['skip'], stat['fail'], stat['row'], stat.get('worse', 0)))
    if not a.apply:
        print(u"（dry run）")
        return
    at = time.strftime('%Y-%m-%d %H:%M:%S')
    conn.execute("""CREATE TABLE IF NOT EXISTS _recut_bak(
                     qid INTEGER PRIMARY KEY, rid INTEGER, old_qtype TEXT, old_stem TEXT,
                     old_options TEXT, old_answer TEXT, new_qtype TEXT, new_stem TEXT,
                     new_options TEXT, new_answer TEXT, at TEXT)""")
    conn.executemany("INSERT OR REPLACE INTO _recut_bak VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                     [b + (at,) for b in bak])
    for qid, rid, oq, os_, oo, oa, nq, ns, no, na in bak:
        conn.execute("UPDATE questions SET qtype=?, stem=?, options=?, answer=? WHERE id=?",
                     (nq, ns, no, na, qid))
    conn.commit()
    print(u"已重建 %d 题，备份 _recut_bak" % len(bak))


if __name__ == '__main__':
    main()
