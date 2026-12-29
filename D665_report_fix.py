#!/usr/bin/env python3
"""D665：修复报错清单中的表格/解析解析错误。
#1283758 已由 D664-OPT 修好，本脚本复核不动；
#1283472 表格拍平 + 解析③推理矛盾 + kp 错标；
#1947384 解析方程组塌陷 + 错别字；
#1889835 题干 1/2 α 分数塌陷 + 解析错字；
#1901479 解析根号/分数塌陷。
默认 dry-run，--apply 落盘；逐题整行备份并写 q_review_log。
"""
import argparse
import datetime
import json
import os
import sqlite3
import sys

sys.path.insert(0, 'E:/jin/netclass')
import config

CODE = 'D665-REPORT'


def must(old, sub, label):
    if sub not in old:
        raise RuntimeError('前置断言失败 [%s]：未找到 %r' % (label, sub[:80]))
    return old


FIXES = {}

# 1283472：表格题
FIXES[1283472] = {
    'stem': [
        ('列表：\nx … ﹣4 ﹣3 ﹣2 ﹣1 0 1 2 3 4 …\ny … 4 3 2 1 2 3 4 5 m …',
         '列表：\nx | … | ﹣4 | ﹣3 | ﹣2 | ﹣1 | 0 | 1 | 2 | 3 | 4 | …\ny | … | 4 | 3 | 2 | 1 | 2 | 3 | 4 | 5 | m | …'),
        ('【IMG:p26684_p7_1.png】）', '【IMG:p26684_p7_1.png】'),
    ],
    'analysis': [
        ('③|x+1|=b−1 有两个不同解 ⇔ 水平线 y=b−1 与 V 形图象交于两点 ⇔ b−1>1，即 b>1．',
         '③方程 |x+1|=b−1 可看成函数 y=|x+1|+1 的图象与直线 y=b 的交点问题；有两个不同交点 ⇔ b＞1，故 b 的取值范围为 b＞1．'),
    ],
    'kp': [('二次函数', '一次函数')],
}

# 1947384：方程组塌陷
_1947384_OLD = ('解：设原长方形的成为a，宽为 b，\n'
                '{b(a +3)= ab +18 {b = 6\n'
                '则 ，解得： ，\n'
                'a(b -3)= ab -21 a = 7\n'
                '所以原长方形的面积是 ab = 6×7 = 42cm²．')
_1947384_NEW = ('解：设原长方形的长为 a，宽为 b，根据题意得：\n'
                'b(a+3) = ab+18\n'
                'a(b−3) = ab−21\n'
                '解得：b=6，a=7．\n'
                '所以原长方形的面积是 ab = 6×7 = 42cm²．')
FIXES[1947384] = {
    'analysis': [(_1947384_OLD, _1947384_NEW)],
}

# 1889835：题干 1/2 α 分数塌陷 + 解析错字
FIXES[1889835] = {
    'stem': [('∠𝐴=1𝛼', '∠𝐴=1/2 𝛼')],
    'analysis': [('坐一个角', '作一个角'), ('垂足为 C₂', '垂足为 C')],
}

# 1901479：解析根号/分数塌陷
_1901479_OLD = ('1 1 1 1\n'
                '∴ 𝐶𝑀 = 𝐶𝐷 = × 3 = 1.5(cm)，𝐵𝑁 = 𝐴𝐵 = × 4 = 2(cm)，\n'
                '2 2 2 2\n'
                '设𝑂𝑁 = 𝑥cm，\n'
                '∴ 𝑂𝑀 = 𝑀𝑁−𝑂𝑁 = (3.5−𝑥)cm，\n'
                '∵ 𝑂𝑀2 +𝑀𝐶2 = 𝑂𝐶2，𝑂𝑁2 +𝐵𝑁2 = 𝑂𝐵2，\n'
                '∴ 𝑂𝑀2 +𝑀𝐶2 = 𝑂𝑁2 +𝐵𝑁2，\n'
                '∴ (3.5−𝑥)² + 1.52 = 𝑥2 + 22，\n'
                '∴ 𝑥 = 1.5，\n'
                '∴ 𝑂𝑁 = 1.5(cm)，\n'
                '∴ 𝑂𝐵 = 𝑂𝑁2 + 𝑀𝐵2 = 1.52 + 22 = 2.5(cm)，\n'
                '∴ 纸杯的直径为2.5 × 2 = 5(cm)．')
_1901479_NEW = ('∴ CM = 1/2 CD = 1/2 × 3 = 1.5(cm)，BN = 1/2 AB = 1/2 × 4 = 2(cm)，\n'
                '设 ON = x cm，\n'
                '∴ OM = MN−ON = (3.5−x) cm，\n'
                '∵ OM² + MC² = OC²，ON² + BN² = OB²，\n'
                '∴ OM² + MC² = ON² + BN²，\n'
                '∴ (3.5−x)² + 1.5² = x² + 2²，\n'
                '∴ x = 1.5，\n'
                '∴ ON = 1.5(cm)，\n'
                '∴ OB = √(ON² + MB²) = √(1.5² + 2²) = 2.5(cm)，\n'
                '∴ 纸杯的直径为 2.5 × 2 = 5(cm)．')
FIXES[1901479] = {
    'stem': [('杯底的直 径', '杯底的直径'), ('直 径为（）', '直径为（）')],
    'analysis': [
        ('到𝑥2 + 22 = (3.5−𝑥)² + 1.52，求出𝑥的值',
         '到 x² + 2² = (3.5−x)² + 1.5²，求出 x 的值'),
        (_1901479_OLD, _1901479_NEW),
    ],
}

DETAIL = {
    1283472: '表格题改为可读竖线表格；修解析③交点条件矛盾；kp 二次函数→一次函数；去题干多余右括号',
    1947384: '重建塌陷方程组与错字（成为→长）',
    1889835: '题干 ∠A=1/2 α 分数塌陷修复；解析坐→作、垂足 C₂→C',
    1901479: '按源卷解析图恢复分数与根号；修题干「直 径」空格',
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    c = sqlite3.connect(config.DB_PATH, timeout=180)
    c.execute('PRAGMA busy_timeout=180000')
    c.row_factory = sqlite3.Row
    cols = [r[1] for r in c.execute('PRAGMA table_info(questions)')]
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bak = os.path.join('E:/jin/netclass/data/backup', 'd665_report_fix_%s.jsonl' % ts)

    plan = []
    for qid, spec in FIXES.items():
        r = c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone()
        if not r:
            raise RuntimeError('题不存在 %s' % qid)
        old = dict(r)
        new = dict(old)
        for field, pairs in spec.items():
            if field not in cols:
                raise RuntimeError('字段不存在 %s' % field)
            s = str(new[field] or '')
            for a, b in pairs:
                must(s, a, '%s.%s' % (qid, field))
                s = s.replace(a, b, 1)
            new[field] = s
        changed = [k for k in new if old[k] != new[k]]
        plan.append((qid, old, new, changed))
        print('#%s 变更字段: %s | %s' % (qid, changed, DETAIL[qid]))

    if not args.apply:
        print('\n[dry-run] 未落盘。加 --apply 执行。')
        return

    os.makedirs(os.path.dirname(bak), exist_ok=True)
    with open(bak, 'w', encoding='utf-8') as f:
        for qid, old, _, _ in plan:
            f.write(json.dumps(old, ensure_ascii=False) + '\n')
    print('逐题整行备份:', bak)

    for qid, old, new, changed in plan:
        sets = ','.join('%s=?' % k for k in changed)
        c.execute('UPDATE questions SET %s WHERE id=?' % sets,
                  [new[k] for k in changed] + [qid])
        c.execute('INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)',
                  (qid, old['resource_id'], CODE, 'fix', DETAIL[qid], 0,
                   datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    c.commit()
    print('落盘完成，共 %d 题' % len(plan))

    # 复核答案/选项/指纹未动
    for qid, old, _, _ in plan:
        row = c.execute('SELECT answer,options,stem,analysis,images FROM questions WHERE id=?', (qid,)).fetchone()
        old_row = c.execute('SELECT * FROM question_fp WHERE qid=?', (qid,)).fetchone()
        assert row['answer'] == old['answer'], qid
        assert row['options'] == old['options'], qid
        print('  #%s answer/options 未动；fingerprint 表记录=%s' % (qid, bool(old_row)))


if __name__ == '__main__':
    main()
