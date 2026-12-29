# -*- coding: utf-8 -*-
"""抽样看原文：无答案到底是"原卷没答案"还是"解析器没抓到"

只读。用法：python tools/survey_gap_sample.py
"""
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import textkit  # noqa: E402

DB = os.path.join(ROOT, 'data', 'app.db')


def pick(c, sql, n):
    return c.execute(sql, (n,)).fetchall()


def main():
    c = sqlite3.connect(DB, timeout=60)
    c.row_factory = sqlite3.Row
    groups = {
        '覆盖率90%+（差几道）': """SELECT * FROM resources WHERE dup_of IS NULL AND parse_status='parsed'
              AND question_count>=8 AND answer_count*1.0/question_count>=0.9
              AND answer_count<question_count ORDER BY random() LIMIT ?""",
        '覆盖率10-30%（大半没抓到）': """SELECT * FROM resources WHERE dup_of IS NULL AND parse_status='parsed'
              AND question_count>=8 AND answer_count*1.0/question_count BETWEEN 0.1 AND 0.3
              ORDER BY random() LIMIT ?""",
        '整卷无答案·20题以上': """SELECT * FROM resources WHERE dup_of IS NULL AND parse_status='noanswer'
              AND question_count>=20 ORDER BY random() LIMIT ?""",
    }
    for gname, sql in groups.items():
        print('\n########## %s' % gname)
        for r in pick(c, sql, 2):
            p = r['path']
            print('\n--- rid %s ｜ %s' % (r['id'], (r['name'] or '')[:40]))
            print('    题 %d ｜ 有答案 %d ｜ ext %s ｜ 文件存在 %s'
                  % (r['question_count'], r['answer_count'], r['ext'], os.path.exists(p)))
            if not os.path.exists(p):
                continue
            try:
                lines, _imgs = textkit.extract_text_lines(p)
            except Exception as e:
                print('    读取失败：%s' % str(e)[:120])
                continue
            lines = [x if isinstance(x, str) else ' '.join(str(y) for y in x)
                     for x in lines]
            lines = [x for x in lines if x.strip()]
            txt = '\n'.join(lines)
            n_ans_hit = sum(1 for x in lines if re.search(r'【答案】|答案\s*[:：]|参考答案', x))
            n_sec = sum(1 for x in lines if re.search(r'^\s*(答案解析|参考答案|答案)', x.strip()))
            print('    文本 %d 行 / %d 字；含答案标记行 %d；答案区标题行 %d'
                  % (len(lines), len(txt), n_ans_hit, n_sec))
            print('    末尾 260 字：%s' % re.sub(r'\s+', ' ', txt[-260:]))
            # 库内：前 3 题答案
            qs = c.execute('SELECT seq,qtype,has_answer,substr(COALESCE(answer,\'\'),1,20) a FROM questions'
                           ' WHERE resource_id=? ORDER BY seq LIMIT 3', (r['id'],)).fetchall()
            for q in qs:
                print('      题%s %s 有答案=%s 答案=%s' % (q['seq'], q['qtype'], q['has_answer'], q['a']))
    try:
        textkit.close_word()
    except Exception:
        pass
    c.close()


if __name__ == '__main__':
    main()
