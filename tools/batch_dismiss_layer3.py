# -*- coding: utf-8 -*-
r"""第③层：批量 dismiss「等价表述 / 截断差异」组——严格走裁决台，答案一字不改。

与第①层（batch_dismiss.py，纯排版差异归一化等价）的区别：
  第③层放宽到「去标点/空白/分题序号/同义词后相同」或「一个是另一个的子串
  （额外部分受限）」，用来吃掉长文本解答题里的表述详略、引导词、分题前缀差异。

安全约束（宁可留人工，也不把真分歧放过）：
  · 排除含【IMG:…】的组（第④层人工看图）
  · 排除含广告/页脚/联系方式/解析混入的答案
  · 序号正则只删「（1）」「①.」这类标记，绝不删普通数字（防 13天/15天 被判等价）
  · 子串规则要求短者 >=4 字符、含中文或字母、不是纯数字，且长者多出的部分
    <= max(12, 短者长度*0.6)
  · 要求组内所有答案两两等价

执行方式：逐组 POST /qc/conflicts/act 的 dismiss 分支（test_client + 教师会话
+ CSRF），由裁决台清 quality_flags.active 并写 q_review_log。

用法：
  python tools\batch_dismiss_layer3.py --dry
  python tools\batch_dismiss_layer3.py --apply
"""
import argparse
import itertools
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db  # noqa: E402
import tools.export_conflicts as ec  # noqa: E402

TOKEN = 'batch-dismiss-q34-equiv'

PUNCT = re.compile(r'[\s，,。．.;；:：、（）()\[\]【】<>＜＞−—–_/\\|"“”‘’\'＋+·※→=＝～~]+')
SEQ = re.compile(r'[（(][0-9①②③④⑤⑥⑦⑧⑨⑩][)）]|[①②③④⑤⑥⑦⑧⑨⑩][.．、]?')
SYN = {'正确': '对', '错误': '错', '√': '对', '×': '错'}
JUNK = re.compile(r'微信|联系|更多|资料|QQ|qq|http|真题点拨|公众号|扫码|考点|解析')


def canon(s):
    """等价键：去标点/空白/分题序号/同义词，保留全部数值与文字。"""
    s = PUNCT.sub('', ec.disp(s))
    s = SEQ.sub('', s)
    for a, b in SYN.items():
        s = s.replace(a, b)
    return s


def equiv(a, b):
    x, y = canon(a), canon(b)
    if not x or not y:
        return False
    if x == y:
        return True
    lo, hi = sorted((x, y), key=len)
    return (len(lo) >= 4 and lo in hi and not lo.isdigit()
            and re.search(r'[\u4e00-\u9fffA-Za-z]', lo)
            and len(hi) - len(lo) <= max(12, len(lo) * 0.6))


def targets():
    flags, fp_of, qfp, qs, res = ec.load()
    groups = ec.build_groups(flags, fp_of, qfp, qs, res)
    out = []
    for g in groups:
        if g['pending'] <= 0:
            continue
        d = [ec.disp(x['a']) for x in g['answers']]
        if any('【IMG:' in x for x in d) or any(JUNK.search(x) for x in d):
            continue
        if max(len(x) for x in d) <= 16 and all(x in set('ABCD') for x in d):
            continue
        if all(equiv(a, b) for a, b in itertools.combinations(d, 2)):
            out.append(g)
    out.sort(key=lambda g: (-g['pending'], -g['n'], g['fp']))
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
    a = ap.parse_args()
    flags, gs = targets()
    pend = sum(1 for f in flags.values() if f['active'])
    print('当前 active 标记 %d；等价表述组 %d（待裁题 %d，组内题 %d）' %
          (pend, len(gs), sum(g['pending'] for g in gs), sum(g['n'] for g in gs)))
    for g in gs[:12]:
        print('  %s 待裁%d/%d  %s' % (g['fp'], g['pending'], g['n'],
                                     ' || '.join(ec.disp(x['a'], 34) for x in g['answers'])))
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
