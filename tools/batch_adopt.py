# -*- coding: utf-8 -*-
r"""第②层：批量 adopt「选择题字母分歧」组——严格走裁决台，不直接 UPDATE 答案。

判定口径（比"短答案"更严，避免把脏答案写进整组题）：
  待裁组 + 组内不含【IMG:…】 + 组内答案最长 <=16 字符
  + 组内所有答案都是 A/B/C/D 单选字母（同一道选择题在不同卷答案字母不一致）
  + 唯一多数派、多数派 >=2 票、多数派各票来自不同卷（无同卷灌票）
  + 采纳值不含换行/制表符

为什么只取纯字母组：其余短答案组大量是等价表述/截断/残片
（如「约为72米」vs「建筑物AB的高度约为72 米」、「为」vs「√(6)」、
「A\n三、判断」），自动 adopt 会把正确答案改坏，应留给第③层人工 dismiss/adopt。

执行方式：逐组 POST /qc/conflicts/act 的 adopt 分支（test_client 模拟教师会话
+ CSRF），由裁决台负责改答案、写 _review_bak / q_review_log / golden_truth、
清 quality_flags.active。

用法：
  python tools\batch_adopt.py --dry     预览目标组
  python tools\batch_adopt.py --apply   执行
  python tools\batch_adopt.py --apply --limit 20   只做前 20 组（从卷 18243 起步）
"""
import argparse
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db  # noqa: E402
import tools.export_conflicts as ec  # noqa: E402

TOKEN = 'batch-adopt-q34-choice'
LETTERS = set('ABCD')
START_RID = 18243


def targets():
    flags, fp_of, qfp, qs, res = ec.load()
    groups = ec.build_groups(flags, fp_of, qfp, qs, res)
    out = []
    for g in groups:
        if g['pending'] <= 0:
            continue
        ans = [a['a'] for a in g['answers']]
        if any('【IMG:' in a for a in ans):
            continue
        if max(len(ec.disp(a)) for a in ans) > 16:
            continue
        if not all(a in LETTERS for a in ans):
            continue
        maj = [a for a in g['answers'] if a['majority']]
        if len(maj) != 1 or maj[0]['votes'] < 2:
            continue
        if len(maj[0]['rids']) < maj[0]['votes']:   # 同卷灌票
            continue
        if re.search(r'[\r\n\t]', maj[0]['a']):
            continue
        out.append({'fp': g['fp'], 'answer': maj[0]['a'], 'votes': maj[0]['votes'],
                    'pending': g['pending'], 'n': g['n'], 'rids': g['rids'],
                    'stem': g['stem']})
    # 卷 18243 的 20 组起步，其余按组内题数降序
    out.sort(key=lambda x: (START_RID not in x['rids'], -x['n'], x['fp']))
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
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    flags, gs = targets()
    if a.limit:
        gs = gs[:a.limit]
    pend = sum(1 for f in flags.values() if f['active'])
    print('当前 active 标记 %d；目标组 %d（待裁题 %d，组内题 %d），卷 %d 起步 %d 组' %
          (pend, len(gs), sum(g['pending'] for g in gs), sum(g['n'] for g in gs),
           START_RID, sum(1 for g in gs if START_RID in g['rids'])))
    for g in gs[:20]:
        print('  %s 采纳 %s (%d票) 待裁%d/%d  %s' %
              (g['fp'], g['answer'], g['votes'], g['pending'], g['n'], g['stem'][:48]))
    if not a.apply:
        print('预览模式，未写库（--apply 才执行）')
        return
    if not gs:
        print('没有目标组，结束')
        return

    import app as A
    c = A.app.test_client()
    with c.session_transaction() as s:
        s['uid'] = teacher_uid()
        s[A.CSRF_FIELD] = TOKEN
    ok, fail, t0 = 0, 0, time.time()
    for g in gs:
        r = c.post('/qc/conflicts/act',
                   data={'fp': g['fp'], 'act': 'adopt', 'answer': g['answer'],
                         A.CSRF_FIELD: TOKEN})
        if r.status_code in (200, 302):
            ok += 1
        else:
            fail += 1
            print('  FAIL %s -> %d' % (g['fp'], r.status_code))
    left = db.q1("SELECT COUNT(*) n, SUM(active) a FROM quality_flags WHERE flag='ans_conflict'")
    logs = db.q1("SELECT COUNT(*) n FROM q_review_log WHERE action='conflict_adopt'")
    gold = db.q1("SELECT COUNT(*) n FROM golden_truth")
    bak = db.q1("SELECT COUNT(*) n FROM _review_bak")
    print('裁决台 adopt 成功 %d 组，失败 %d 组（%.1fs）' % (ok, fail, time.time() - t0))
    print('quality_flags 总 %d / active %d；conflict_adopt 日志 %d；golden_truth %d；_review_bak %d' %
          (left['n'], left['a'], logs['n'], gold['n'], bak['n']))


if __name__ == '__main__':
    main()
