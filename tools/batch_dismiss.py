# -*- coding: utf-8 -*-
r"""第①层：批量 dismiss「归一化假分歧」组——严格走裁决台，不碰答案。

判定口径（与推荐分析、qa.norm_answer 一致）：
  待裁组 + 组内答案归一化后完全一致 + 组内不含【IMG:…】图片标记。
  「归一化」只抹平空白/全半角标点/末尾句读；含图片标记的答案一律留给人工看图。

执行方式：逐组 POST /qc/conflicts/act 的 dismiss 分支（test_client 模拟教师会话
+ CSRF），由裁决台负责清 quality_flags.active 并写 q_review_log，绝不直接
UPDATE questions.answer / quality_flags。

用法：
  python tools\batch_dismiss.py --dry     预览目标组
  python tools\batch_dismiss.py --apply   执行
  python tools\batch_dismiss.py --apply --fps a,b,c   指定指纹（应急）
"""
import argparse
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db  # noqa: E402
import qa  # noqa: E402
import tools.export_conflicts as ec  # noqa: E402

TOKEN = 'batch-dismiss-q34-norm'


def targets(only=None):
    flags, fp_of, qfp, qs, res = ec.load()
    groups = ec.build_groups(flags, fp_of, qfp, qs, res)
    out = []
    for g in groups:
        if g['pending'] <= 0:
            continue
        answers = [a['a'] for a in g['answers']]
        if any('【IMG:' in a for a in answers):
            continue
        if len({qa.norm_answer(a) for a in answers}) == 1:
            if only and g['fp'] not in only:
                continue
            out.append(g)
    return flags, out


def teacher_uid():
    u = db.q1("SELECT id FROM users WHERE role='teacher' AND disabled=0 ORDER BY id LIMIT 1")
    if not u:
        raise RuntimeError('库里没有可用的 teacher 账号')
    return u['id']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--fps', default='')
    a = ap.parse_args()
    only = {x.strip() for x in a.fps.split(',') if x.strip()} or None
    flags, gs = targets(only)
    pend = sum(1 for f in flags.values() if f['active'])
    print('当前 active 标记 %d；目标组 %d（待裁题 %d，组内题 %d）' %
          (pend, len(gs), sum(g['pending'] for g in gs), sum(g['n'] for g in gs)))
    for g in gs[:8]:
        print('  %s 待裁%d/%d  %s' % (g['fp'], g['pending'], g['n'],
                                     ' / '.join(ec.disp(x['a'], 30) for x in g['answers'])))
    if not a.apply:
        print('预览模式，未写库（--apply 才执行）')
        return
    if not gs:
        print('没有目标组，结束')
        return

    import app as A
    uid = teacher_uid()
    c = A.app.test_client()
    with c.session_transaction() as s:
        s['uid'] = uid
        s[A.CSRF_FIELD] = TOKEN
    # 先探一组，确认会话、CSRF、裁决台都通
    probe = c.post('/qc/conflicts/act',
                   data={'fp': gs[0]['fp'], 'act': 'dismiss', A.CSRF_FIELD: TOKEN})
    if probe.status_code not in (200, 302):
        raise RuntimeError('裁决台探测失败：HTTP %d %s' % (probe.status_code, probe.data[:200]))
    ok, fail = 1, 0
    t0 = time.time()
    for g in gs[1:]:
        r = c.post('/qc/conflicts/act',
                   data={'fp': g['fp'], 'act': 'dismiss', A.CSRF_FIELD: TOKEN})
        if r.status_code in (200, 302):
            ok += 1
        else:
            fail += 1
            print('  FAIL %s -> %d' % (g['fp'], r.status_code))
    left = db.q1("SELECT COUNT(*) n, SUM(active) a FROM quality_flags WHERE flag='ans_conflict'")
    logs = db.q1("SELECT COUNT(*) n FROM q_review_log WHERE action='conflict_dismiss'")
    print('裁决台 dismiss 成功 %d 组，失败 %d 组（%.1fs）' % (ok, fail, time.time() - t0))
    print('quality_flags: 总 %d / active %d；conflict_dismiss 日志 %d 条' %
          (left['n'], left['a'], logs['n']))


if __name__ == '__main__':
    main()
