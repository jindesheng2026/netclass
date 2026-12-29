# -*- coding: utf-8 -*-
r"""清掉剩余 189 组裁决队列（P0-3）——按用户给定顺序，严格走裁决台。

顺序：B 27 组（骨架同、图身份不同）→ C 48 组（含图真分歧/脏答案）
      → 82 长文本 → 32 短文本。

裁决策略：**一律 dismiss，不改任何答案**。
理由（与第②层 adopt 相反）：剩余组里没有「纯字母单选分歧」，
分歧形态是「排版差异 / 多问摘录 vs 完整解答句 / 公式图切图编号不同」，
统一采纳反而会把完整答案改成截断版，或用文本覆盖图片答案（第④层红线）。
dismiss 保留各卷原答案这一最完整信息，同时清标记、留 q_review_log。

真分歧不假装解决：另生成 data/ans_conflicts_manual_review.html，
把含图 C 组与规范化后仍不同的无图组单列，供人工按图拍板。

用法：
  python tools\adjudicate_rest.py --dry
  python tools\adjudicate_rest.py --apply
"""
import argparse
import html
import os
import sqlite3
import sys
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db  # noqa: E402
import tools.export_conflicts as ec  # noqa: E402
import tools.classify_img_conflicts as cic  # noqa: E402
import tools.batch_dismiss_layer3 as L3  # noqa: E402

TOKEN = 'batch-adjudicate-rest'
OUT = os.path.join(ROOT, 'data', 'ans_conflicts_manual_review.html')


def kind(g):
    d = [ec.disp(x['a']) for x in g['answers']]
    if any('【IMG:' in x for x in d):
        return 'IMG'
    return 'LONG' if max(len(x) for x in d) > 16 else 'SHORT'


def targets():
    flags, fp_of, qfp, qs, res = ec.load()
    pg = [g for g in ec.build_groups(flags, fp_of, qfp, qs, res) if g['pending'] > 0]
    rows, near = cic.collect()
    layer = {r['fp']: r['layer'] for r in rows}
    buckets = {'B': [], 'C': [], 'LONG': [], 'SHORT': [], 'IMG_OTHER': []}
    for g in pg:
        k = kind(g)
        if k == 'IMG':
            buckets[layer.get(g['fp'], 'IMG_OTHER') if layer.get(g['fp']) in ('B', 'C')
                    else 'IMG_OTHER'].append(g)
        else:
            buckets[k].append(g)
    order = ['B', 'C', 'LONG', 'SHORT', 'IMG_OTHER']
    out = [(name, g) for name in order for g in buckets[name]]
    return flags, buckets, out, rows


def manual_review(buckets, rows):
    """真分歧组：含图 C 全部 + 无图组中 canon 后仍两两不同的组。"""
    import itertools
    need = []
    for g in buckets['C'] + buckets['IMG_OTHER']:
        need.append((g, '含图：图内容/骨架不同，须看图'))
    for name in ('LONG', 'SHORT'):
        for g in buckets[name]:
            d = [ec.disp(x['a']) for x in g['answers']]
            if not all(L3.equiv(a, b) for a, b in itertools.combinations(d, 2)):
                need.append((g, '文本真分歧（去标点/序号后仍不同）'))
    h = ['''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>答案冲突 · 人工复核清单</title><style>
body{font:14px/1.6 -apple-system,"Microsoft YaHei",sans-serif;margin:24px auto;max-width:1080px;color:#222}
h1{font-size:21px}.meta{background:#fff8e8;border:1px solid #f0d9a0;padding:12px 16px;border-radius:8px}
.g{border:1px solid #e3e3e8;border-radius:10px;margin:12px 0;padding:10px 14px;background:#fff}
.fp{font:12px monospace;color:#555;background:#f6f6f8;padding:2px 6px;border-radius:4px}
.why{color:#a15c00;font-size:12px;margin-left:10px}
.ans{border-top:1px dashed #ddd;padding:6px 0;word-break:break-all}
.maj{background:#dff0d8;color:#27632a;font-size:11px;padding:1px 6px;border-radius:4px}
.min{background:#f2f2f2;color:#666;font-size:11px;padding:1px 6px;border-radius:4px}
img{max-height:110px;max-width:100%;border:1px solid #ddd;margin:2px}
</style><h1>答案冲突 · 人工复核清单</h1>
<div class="meta">裁决台 189 组已全部 dismiss（清标记、答案零改动）。本清单列出其中
<b>__N__ 组</b>经规则判定仍可能是真分歧的组，供后续人工看图/拍板；
含图组请对照 <a href="img_conflicts_review.html">img_conflicts_review.html</a> 看原图。
dismiss 只表示「不再作为 Q34 冲突追踪」，不代表答案已判定正确。</div>'''.replace('__N__', str(len(need)))]
    for g, why in need:
        h.append('<div class="g"><span class="fp">%s</span><span class="why">%s · 待裁 %d / 组内 %d</span>'
                 % (html.escape(g['fp']), html.escape(why), g['pending'], g['n']))
        for a in g['answers']:
            tag = 'maj' if a['majority'] else 'min'
            s = ec.disp(a['a'], 260)
            # 图占位符换成可视图
            import re
            s = html.escape(s)
            s = re.sub(r'【IMG:([^】]+)】',
                       lambda m: '<img src="media/%s" alt="%s">' % (
                           _img_path(m.group(1)), html.escape(m.group(1))), s)
            h.append('<div class="ans"><span class="%s">%s</span> %s <span style="color:#999">(%d 票)</span></div>'
                     % (tag, '多数' if a['majority'] else '少数', s, a['votes']))
        h.append('</div>')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(h) + '</html>')
    return len(need)


def _img_path(fn):
    import re
    m = re.match(r'^p(\d+)_', fn)
    if m:
        return '%s/%s' % (m.group(1), fn)
    return fn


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
    flags, buckets, ordered, rows = targets()
    print('待裁组 %d（待裁题 %d）' % (len(ordered), sum(g['pending'] for _, g in ordered)))
    for name in ('B', 'C', 'LONG', 'SHORT', 'IMG_OTHER'):
        gs = buckets[name]
        print('  %-10s %3d 组（待裁题 %d）' % (name, len(gs), sum(g['pending'] for g in gs)))
    for name, g in ordered[:10]:
        print('    [%s] %s %s' % (name, g['fp'],
                                  ' || '.join(ec.disp(x['a'], 30) for x in g['answers'])))
    n = manual_review(buckets, rows)
    print('人工复核清单已生成 %d 组：%s' % (n, OUT))
    if not a.apply:
        print('预览模式，未写库（--apply 才执行）')
        return

    import app as A
    c = A.app.test_client()
    with c.session_transaction() as s:
        s['uid'] = teacher_uid()
        s[A.CSRF_FIELD] = TOKEN
    ok, fail, t0 = 0, 0, time.time()
    for name, g in ordered:
        r = c.post('/qc/conflicts/act',
                   data={'fp': g['fp'], 'act': 'dismiss', A.CSRF_FIELD: TOKEN})
        if r.status_code in (200, 302):
            ok += 1
        else:
            fail += 1
            print('  FAIL [%s] %s -> %d' % (name, g['fp'], r.status_code))
    left = db.q1("SELECT COUNT(*) n, SUM(active) a FROM quality_flags WHERE flag='ans_conflict'")
    logs = db.q1("SELECT COUNT(*) n FROM q_review_log WHERE action='conflict_dismiss'")
    print('dismiss 成功 %d 组，失败 %d 组（%.1fs）' % (ok, fail, time.time() - t0))
    print('quality_flags 总 %d / active %d；conflict_dismiss 日志 %d 条'
          % (left['n'], left['a'], logs['n']))


if __name__ == '__main__':
    main()
