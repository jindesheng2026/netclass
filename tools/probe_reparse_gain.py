# -*- coding: utf-8 -*-
"""诊断：被判无答案的卷，用当前解析器重解析能救回多少

只读库、不写库；解析产物写到临时 media 目录。
用法：python tools/probe_reparse_gain.py [年级] [学科] [样本上限]
例：  python tools/probe_reparse_gain.py 九年级 物理 40
"""
import os
import random
import sqlite3
import sys
import tempfile
import time

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.path.insert(0, ROOT)

import parser  # noqa: E402
import textkit  # noqa: E402

GRADE = sys.argv[1] if len(sys.argv) > 1 else '九年级'
SUBJECT = sys.argv[2] if len(sys.argv) > 2 else '物理'
LIMIT = int(sys.argv[3]) if len(sys.argv) > 3 else 40

DB = os.path.join(ROOT, 'data', 'app.db')
TMP = tempfile.mkdtemp(prefix='reparse_')
parser.MEDIA_DIR = TMP


def main():
    random.seed(11)
    c = sqlite3.connect(DB, timeout=60)
    c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT * FROM resources
                        WHERE dup_of IS NULL AND grade=? AND subject=?
                          AND parse_status IN ('noanswer','parsed')
                          AND COALESCE(answer_count,0)*1.0/NULLIF(question_count,0) < 0.3
                          AND question_count>=8 AND ext IN ('.doc','.docx','.pdf')
                        ORDER BY id""", (GRADE, SUBJECT)).fetchall()
    print('%s %s：候选 %d 张（整卷无答案或覆盖率<30%%）' % (GRADE, SUBJECT, len(rows)))
    sample = random.sample(rows, min(LIMIT, len(rows)))
    ok_sets = 0
    gain_q = gain_ans = 0
    old_ans = old_q = 0
    detail = []
    t0 = time.time()
    for i, r in enumerate(sample, 1):
        if not os.path.exists(r['path']):
            continue
        try:
            st, qs, msg, quality = parser.parse_resource(dict(r))
        except Exception as e:
            detail.append((r['id'], r['name'][:34], 'EXC %s' % type(e).__name__, 0, 0, 0, 0))
            continue
        n_q = len(qs)
        n_a = sum(1 for q in qs if q.get('has_answer'))
        o_q = r['question_count'] or 0
        o_a = r['answer_count'] or 0
        old_q += o_q
        old_ans += o_a
        gain_q += n_q
        gain_ans += n_a
        if n_a >= 3:
            ok_sets += 1
        detail.append((r['id'], r['name'][:34], st, o_q, o_a, n_q, n_a))
        if i % 5 == 0:
            print('   ...%d/%d  %.0fs  已能救回 %d 张' % (i, len(sample), time.time() - t0, ok_sets), flush=True)

    print('\n样本 %d 张，耗时 %.0fs' % (len(detail), time.time() - t0))
    print('  原来：题 %d，有答案 %d（%.0f%%）' % (old_q, old_ans, 100.0 * old_ans / max(old_q, 1)))
    print('  重解析：题 %d，有答案 %d（%.0f%%）' % (gain_q, gain_ans, 100.0 * gain_ans / max(gain_q, 1)))
    print('  能救回（答案≥3 道）%d 张 / %d 张 = %.1f%%' % (ok_sets, len(detail), 100.0 * ok_sets / max(len(detail), 1)))
    print('\n明细（id | 原题/原答案 → 新题/新答案）：')
    for d in detail:
        print('  %8d %-34s %-9s %2d/%-2d -> %2d/%-2d' % (d[0], d[1], d[2], d[3], d[4], d[5], d[6]))
    try:
        textkit.close_word()
    except Exception:
        pass
    c.close()


if __name__ == '__main__':
    main()
