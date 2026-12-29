# -*- coding: utf-8 -*-
"""探测：被判"没答案"的卷，原文里到底有没有答案痕迹

随机抽样，读原文件文本，检测答案区标题 / 【答案】 / 故答案为 / 解答： 等标记。
只读，不写库。用法：python tools/probe_missing.py [样本数]
"""
import os
import random
import re
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import textkit  # noqa: E402

DB = os.path.join(ROOT, 'data', 'app.db')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 60

HEAD = re.compile(r'^\s*(答案解析部分|答案解析|答案与解析|参考答案|答案部分|试卷答案|答案)\s*[:：]?\s*$')
INLINE = re.compile(r'【答案】|故答案为|答案\s*[：:]|解答\s*[:：]|解析\s*[:：]')


def lines_of(path):
    lines, _ = textkit.extract_text_lines(path)
    out = []
    for x in lines:
        out.append(x if isinstance(x, str) else ' '.join(str(y) for y in x))
    return [x for x in out if x.strip()]


def main():
    random.seed(7)
    c = sqlite3.connect(DB, timeout=60)
    c.row_factory = sqlite3.Row
    pools = {
        'A.整卷无答案(noanswer)': """SELECT * FROM resources WHERE dup_of IS NULL AND parse_status='noanswer'
              AND answer_count=0 AND question_count>=8 AND ext IN ('.doc','.docx','.pdf')""",
        'B.部分缺·覆盖率<30%(parsed)': """SELECT * FROM resources WHERE dup_of IS NULL AND parse_status='parsed'
              AND question_count>=10 AND answer_count>0 AND answer_count*1.0/question_count<0.3
              AND ext IN ('.doc','.docx','.pdf')""",
    }
    for gname, sql in pools.items():
        allrows = c.execute(sql).fetchall()
        sample = random.sample(allrows, min(N, len(allrows)))
        stat = {'有答案区标题': 0, '只有内嵌答案标记': 0, '两者都有': 0, '没有任何答案痕迹': 0}
        nofile = 0
        lowtext = 0
        t0 = time.time()
        for i, r in enumerate(sample, 1):
            p = r['path']
            if not os.path.exists(p):
                nofile += 1
                continue
            try:
                lines = lines_of(p)
            except Exception:
                nofile += 1
                continue
            txt = '\n'.join(lines)
            head = any(HEAD.match(x) for x in lines)
            inline = len(INLINE.findall(txt))
            # 文本量相对题数过少 → 提取不完整
            if r['question_count'] and len(txt) / max(r['question_count'], 1) < 60:
                lowtext += 1
            if head and inline >= 2:
                stat['两者都有'] += 1
            elif head:
                stat['有答案区标题'] += 1
            elif inline >= 2:
                stat['只有内嵌答案标记'] += 1
            else:
                stat['没有任何答案痕迹'] += 1
            if i % 10 == 0:
                print('    ...%d/%d  %.0fs' % (i, len(sample), time.time() - t0), flush=True)
        print('\n## %s  总体 %d 张，抽样 %d 张，耗时 %.0fs'
              % (gname, len(allrows), len(sample), time.time() - t0))
        for k, v in stat.items():
            print('   %-16s %3d 张  %5.1f%%' % (k, v, 100.0 * v / max(len(sample), 1)))
        print('   文件缺失/读取失败 %d；文本量可疑偏少 %d' % (nofile, lowtext))
    try:
        textkit.close_word()
    except Exception:
        pass
    c.close()


if __name__ == '__main__':
    main()
