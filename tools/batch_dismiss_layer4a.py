# -*- coding: utf-8 -*-
r"""第④层 A：批量 dismiss「图内容相同、只是切图文件名不同」的冲突组。

与第①/③层的区别：这里比的是**图内容身份**，不是文本。
  · 图文件按 p<卷号>_<序号>.png 定位 data/media/<卷号>/，取 MD5；
    MD5 不同但 dHash<=6 且尺寸接近的用并查集合为同一张图。
  · 去图文本骨架复用第③层 canon。
  · 只接纳「所有答案的 (骨架, 图身份序列) 完全一致」的组（classify_img_conflicts 的 A 层），
    即纯粹由同一张图在不同卷被切成不同文件名造成的假分歧。

执行方式：逐组 POST /qc/conflicts/act 的 dismiss 分支（test_client + 教师会话 + CSRF），
由裁决台清 quality_flags.active 并写 q_review_log；**不改任何答案**。

用法：
  python tools\batch_dismiss_layer4a.py --dry
  python tools\batch_dismiss_layer4a.py --apply
"""
import argparse
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db  # noqa: E402
import tools.export_conflicts as ec  # noqa: E402
import tools.classify_img_conflicts as cic  # noqa: E402

TOKEN = 'batch-dismiss-layer4a-img'


def targets():
    rows, _near = cic.collect()
    a = [r for r in rows if r['layer'] == 'A']
    a.sort(key=lambda r: (-r['pending'], -r['n'], r['fp']))
    return a


def teacher_uid():
    u = db.q1("SELECT id FROM users WHERE role='teacher' AND disabled=0 ORDER BY id LIMIT 1")
    if not u:
        raise RuntimeError('库里没有可用的 teacher 账号')
    return u['id']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    flags, fp_of, qfp, qs, res = ec.load()
    pend = sum(1 for f in flags.values() if f['active'])
    gs = targets()
    print('当前 active 标记 %d；A 层可判同图组 %d（待裁题 %d，组内题 %d）' %
          (pend, len(gs), sum(g['pending'] for g in gs), sum(g['n'] for g in gs)))
    for g in gs:
        print('  %s 待裁%d/%d  %s' % (g['fp'], g['pending'], g['n'],
                                     ' || '.join(ec.disp(x['raw'], 40) for x in g['answers'])))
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
                   data={'fp': g['fp'], 'act': 'dismiss', A.CSRF_FIELD: TOKEN})
        if r.status_code in (200, 302):
            ok += 1
        else:
            fail += 1
            print('  FAIL %s -> %d' % (g['fp'], r.status_code))
    left = db.q1("SELECT COUNT(*) n, SUM(active) a FROM quality_flags WHERE flag='ans_conflict'")
    logs = db.q1("SELECT COUNT(*) n FROM q_review_log WHERE action='conflict_dismiss'")
    print('裁决台 dismiss 成功 %d 组，失败 %d 组（%.1fs）' % (ok, fail, time.time() - t0))
    print('quality_flags 总 %d / active %d；conflict_dismiss 日志 %d 条' %
          (left['n'], left['a'], logs['n']))


if __name__ == '__main__':
    main()
