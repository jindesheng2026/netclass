# -*- coding: utf-8 -*-
"""扫描 fill_answers.fp 回填指纹的误配风险

fp() 只看题干前 26 字 + 长度分桶（±8 字），不看题型、不看选项。
风险：同题干但题型/选项顺序不同的题，答案会被互抄。

用法：python tools/audit_fp_risk.py [--dump]
"""
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')


def fp(stem, n=26):
    s = re.sub(r'【IMG:[^】]*】', '', stem or '')
    s = re.sub(r'^\s*(?:第)?\d{1,3}\s*[．.、,，)）:：]\s*', '', s)
    s = re.sub(r'[\s，。；：、．,.;:()（）\[\]【】“”"\'‘’—－\-]', '', s)
    return s[:n], len(s)


def opt_key(opts):
    try:
        arr = json.loads(opts) if opts else []
    except Exception:
        return ''
    if not isinstance(arr, list):
        return ''
    return '|'.join(re.sub(r'\s+', '', str(x)) for x in arr)


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT id, stem, answer, qtype, options, resource_id
                        FROM questions WHERE has_answer=1 AND COALESCE(answer,'')<>''
                        AND length(stem)>8 AND length(answer)<=200""").fetchall()
    print('有答案题 %d' % len(rows))

    groups = defaultdict(list)
    for r in rows:
        k, ln = fp(r['stem'])
        if len(k) < 12:
            continue
        groups[(k, ln // 8)].append(r)

    risk_qtype = risk_opts = risk_ans = 0
    samples = []
    for (k, b), g in groups.items():
        if len(g) < 2:
            continue
        qts = set(x['qtype'] for x in g)
        oks = set(opt_key(x['options']) for x in g) - {''}
        ans = set((x['answer'] or '').strip() for x in g)
        q_bad = len(qts) > 1
        o_bad = len(oks) > 1
        a_bad = len(ans) > 1
        if q_bad:
            risk_qtype += 1
        if o_bad:
            risk_opts += 1
        if a_bad:
            risk_ans += 1
        if (q_bad or o_bad) and len(samples) < 8:
            samples.append({
                'key': k[:30], 'bucket': b, 'n': len(g),
                'qtypes': sorted(qts), 'opt_variants': len(oks),
                'answers': sorted(ans)[:4],
                'ids': [x['id'] for x in g[:4]],
            })

    print('指纹组 %d' % len(groups))
    print('组内题型不一致  %d 组' % risk_qtype)
    print('组内选项不一致  %d 组' % risk_opts)
    print('组内答案不一致  %d 组' % risk_ans)
    for s in samples:
        print('  ·', s)

    # 无答案题若按 fp 回填，会落进多少"不一致组"
    empty = c.execute("""SELECT id, stem FROM questions WHERE has_answer=0 AND length(stem)>10""").fetchall()
    bad_keys = set()
    for (k, b), g in groups.items():
        if len(g) < 2:
            continue
        if len(set(x['qtype'] for x in g)) > 1 or len(set(opt_key(x['options']) for x in g) - {''}) > 1:
            bad_keys.add(k)
    hit = 0
    for r in empty:
        k, ln = fp(r['stem'])
        if len(k) >= 12 and k in bad_keys:
            hit += 1
    print('无答案题中，按 fp 会匹配到"不一致组"的：%d / %d（%.1f%%）' % (hit, len(empty), 100.0 * hit / max(1, len(empty))))
    c.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
