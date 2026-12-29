# -*- coding: utf-8 -*-
"""数据一致性体检（只读）：孤儿记录、题号对不上、分数对不上

用法：python tools/audit_consistency.py
"""
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')

ok = fail = 0
bad = []


def chk(n, c, e=''):
    global ok, fail
    if c:
        ok += 1
        print('  [OK]   %s %s' % (n, e))
    else:
        fail += 1
        bad.append('%s %s' % (n, e))
        print('  [!!]   %s %s' % (n, e))


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    q = lambda s, a=(): c.execute(s, a).fetchone()[0]

    print('1) 题目表')
    chk('题目指向的资源都存在',
        q("""SELECT COUNT(*) FROM questions x WHERE NOT EXISTS
             (SELECT 1 FROM resources r WHERE r.id=x.resource_id)""") == 0,
        '孤儿 %d' % q("""SELECT COUNT(*) FROM questions x WHERE NOT EXISTS
                        (SELECT 1 FROM resources r WHERE r.id=x.resource_id)"""))
    chk('题号无空值', q('SELECT COUNT(*) FROM questions WHERE id IS NULL') == 0)
    dup = q("""SELECT COUNT(*) FROM (SELECT id FROM questions GROUP BY id HAVING COUNT(*)>1)""")
    chk('题目主键唯一', dup == 0, '重复 %d' % dup)

    print('\n2) 资源表')
    chk('资源总数 %d' % q('SELECT COUNT(*) FROM resources'), True)
    chk('可判分题数已与实际一致',
        q("""SELECT COUNT(*) FROM resources r LEFT JOIN
             (SELECT resource_id, SUM(CASE WHEN has_answer=1 AND COALESCE(opts_bad,0)=0 THEN 1 ELSE 0 END) n
              FROM questions GROUP BY resource_id) t ON t.resource_id=r.id
             WHERE r.dup_of IS NULL AND COALESCE(r.answer_count,0) <> COALESCE(t.n,0)""") == 0,
        '不一致 %d' % q("""SELECT COUNT(*) FROM resources r LEFT JOIN
             (SELECT resource_id, SUM(CASE WHEN has_answer=1 AND COALESCE(opts_bad,0)=0 THEN 1 ELSE 0 END) n
              FROM questions GROUP BY resource_id) t ON t.resource_id=r.id
             WHERE r.dup_of IS NULL AND COALESCE(r.answer_count,0) <> COALESCE(t.n,0)"""))
    chk('去重标记指向的卷都存在',
        q("""SELECT COUNT(*) FROM resources r WHERE r.dup_of IS NOT NULL AND NOT EXISTS
             (SELECT 1 FROM resources p WHERE p.id=r.dup_of)""") == 0)

    print('\n3) 考试与答题')
    orphan_ans = q("""SELECT COUNT(*) FROM answers a WHERE NOT EXISTS
                      (SELECT 1 FROM exams e WHERE e.id=a.exam_id)""")
    chk('答题记录都有考试', orphan_ans == 0, '孤儿 %d' % orphan_ans)
    orphan_ex = q("""SELECT COUNT(*) FROM exams e WHERE NOT EXISTS
                     (SELECT 1 FROM users u WHERE u.id=e.user_id)""")
    chk('考试都有学员', orphan_ex == 0, '孤儿 %d' % orphan_ex)

    mismatch_q = mismatch_score = empty_ids = 0
    total = 0
    for e in c.execute("""SELECT id, question_ids, score, status FROM exams"""):
        total += 1
        try:
            ids = json.loads(e['question_ids'] or '[]')
        except Exception:
            ids = []
        if not ids:
            empty_ids += 1
            continue
        got = [x[0] for x in c.execute('SELECT question_id FROM answers WHERE exam_id=?', (e['id'],))]
        if set(got) != set(ids):
            mismatch_q += 1
        if e['status'] == 'done':
            ssum = c.execute('SELECT COALESCE(SUM(final_score),0) FROM answers WHERE exam_id=?',
                             (e['id'],)).fetchone()[0]
            if abs(float(ssum or 0) - float(e['score'] or 0)) > 0.51:
                mismatch_score += 1
    chk('考试共 %d 场' % total, True)
    chk('试卷题号与答题记录一一对应', mismatch_q == 0, '不一致 %d 场' % mismatch_q)
    chk('没有空卷', empty_ids == 0, '空卷 %d 场' % empty_ids)
    chk('已交卷分数 = 各题得分之和', mismatch_score == 0, '不一致 %d 场' % mismatch_score)

    print('\n4) 卡密与批次')
    chk('批次都指向存在的卡密',
        q("""SELECT COUNT(*) FROM make_batches b WHERE NOT EXISTS
             (SELECT 1 FROM redeem_codes c WHERE c.id=b.code_id)""") == 0)
    chk('卷子都指向存在的批次',
        q("""SELECT COUNT(*) FROM make_papers p WHERE NOT EXISTS
             (SELECT 1 FROM make_batches b WHERE b.id=p.batch_id)""") == 0)
    chk('卡密编码无重复',
        q("""SELECT COUNT(*) FROM (SELECT code_key FROM redeem_codes
             WHERE code_key IS NOT NULL GROUP BY code_key HAVING COUNT(*)>1)""") == 0)

    print('\n5) 其他表')
    for tb, fk, parent in (('paper_drafts', 'user_id', 'users'),
                           ('plans', 'student_id', 'users'),
                           ('homework', 'student_id', 'users'),
                           ('schedules', 'plan_id', 'plans')):
        try:
            n = q('SELECT COUNT(*) FROM %s x WHERE NOT EXISTS (SELECT 1 FROM %s p WHERE p.id=x.%s)'
                  % (tb, parent, fk))
            chk('%s 无孤儿' % tb, n == 0, '孤儿 %d' % n)
        except Exception as e:
            print('  [--]   %s 跳过（%s）' % (tb, e))

    c.close()
    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for b in bad:
        print('  ·', b)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
