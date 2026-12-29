# -*- coding: utf-8 -*-
"""第④层：含【IMG:】答案冲突组的区分规则（只读，不改库、不裁决）。

背景
----
【IMG:p<卷号>_<序号>.png】不是「图片答案」，是解析时把 Word 公式/绘图对象
或插图切成图片后留下的占位符。文件名只说明「从哪卷的第几张切出来」，
同一张公式图在不同卷/不同副本里会被切成不同文件名，因此
**文件名不同 ≠ 图内容不同**，绝不能按文本比答案。

三层判据
--------
1) 图身份：按文件名前缀定位 data/media/<rid>/<fn>（wmf/emf 回退同名 png），
   取 MD5；MD5 不同但 dHash 距离 <=6 且尺寸接近的，用并查集合为同一张图。
2) 去图文本骨架：先剥掉【IMG:…】，再按第③层 canon 去标点/空白/分题序号/同义词。
3) 答案结构：纯图 / 图文混合 / 纯文本；图分级交给 imgkind（eq/sm/fig/wide/hide）。

分层（A 可自动、B/C 必须看图）
------------------------------
A 可判同图   所有答案的 (骨架, 图身份序列) 完全一致 -> 纯文件名差异，可 dismiss
B 文本同图不同 骨架一致但图身份/图数不同 -> 多为「一版丢了公式图」，保留有图那版
C 需人工     骨架本身不同 / 文件缺失 -> 真分歧或脏答案，人工看图后 adopt 或 dismiss

用法
----
python tools/classify_img_conflicts.py            # 输出 CSV + 可视图 HTML
python tools/classify_img_conflicts.py --brief   # 只打印分层统计
"""
import os
import re
import sys
import csv
import html
import hashlib
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import config
import imgkind
import tools.export_conflicts as ec

DATA = os.path.join(ROOT, 'data')
MEDIA = config.MEDIA_DIR
OUT_CSV = os.path.join(DATA, 'img_conflicts_rules.csv')
OUT_HTML = os.path.join(DATA, 'img_conflicts_review.html')
FP_RE = re.compile(r'^p(\d+)_(\d+)\.(.+)$', re.I)
IMG_RE = re.compile(r'【IMG:([^】]+)】')
PUNCT = re.compile(r'[\s，,。．.;；:：、（）()\[\]【】<>＜＞−—–_/\\|"“”‘’\'＋+·※→=＝～~]+')
SEQ = re.compile(r'[（(][0-9①②③④⑤⑥⑦⑧⑨⑩][)）]|[①②③④⑤⑥⑦⑧⑨⑩][.．、]?')
SYN = {'正确': '对', '错误': '错', '√': '对', '×': '错'}
DHASH_MAX = 6          # 感知哈希判「同一张图」的最大距离
_cache = {}


def info(fn):
    """解析单个图标记 -> 文件信息（内容身份、分级、尺寸、感知哈希）。"""
    if fn in _cache:
        return _cache[fn]
    d = {'fn': fn, 'path': None, 'md5': None, 'kind': None, 'wh': (0, 0), 'dh': None}
    m = FP_RE.match(fn)
    p = os.path.join(MEDIA, m.group(1), fn) if m else None
    if p and not os.path.isfile(p):
        stem, ext = os.path.splitext(fn)
        if ext.lower() in ('.wmf', '.emf') and m:
            p = os.path.join(MEDIA, m.group(1), stem + '.png')
    if p and os.path.isfile(p):
        d['path'] = p
        d['md5'] = hashlib.md5(open(p, 'rb').read()).hexdigest()
        d['kind'] = imgkind.kind(p, office=os.path.splitext(fn)[1].lower() in ('.wmf', '.emf'))
        try:
            from PIL import Image
            with Image.open(p) as im:
                d['wh'] = im.size
                px = list(im.convert('L').resize((9, 8)).getdata())
                d['dh'] = ''.join('1' if px[i * 9 + j] > px[i * 9 + j + 1] else '0'
                                  for i in range(8) for j in range(8))
        except Exception:
            pass
    _cache[fn] = d
    return d


def dhash_dist(a, b):
    if not a or not b:
        return 99
    return sum(x != y for x, y in zip(a, b))


def canon(s):
    """第③层同款：去图 -> 去标点/空白/分题序号/同义词。"""
    s = IMG_RE.sub('', ec.disp(s))
    s = PUNCT.sub('', s)
    s = SEQ.sub('', s)
    for a, b in SYN.items():
        s = s.replace(a, b)
    return s


def build_identity():
    """并查集：MD5 不同但视觉近似（dHash<=6、尺寸接近）的图合并为同一身份。"""
    have = [d for d in _cache.values() if d['path']]
    parent = {d['md5']: d['md5'] for d in have}

    def find(x):
        while parent.get(x, x) != x:
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    fs = [d for d in have if d['dh']]
    near = []
    for i, a in enumerate(fs):
        for b in fs[i + 1:]:
            if a['md5'] == b['md5']:
                continue
            if (a['wh'][0] and b['wh'][0] and
                    abs(a['wh'][0] - b['wh'][0]) / max(a['wh'][0], b['wh'][0]) > 0.15):
                continue
            dd = dhash_dist(a['dh'], b['dh'])
            if dd <= DHASH_MAX:
                near.append((a, b, dd))
                union(a['md5'], b['md5'])
    return find, near


def answer_key(s, find):
    """答案的规范表示：(骨架, 图身份序列)。任一图文件缺失则返回 None。"""
    ds = [info(x) for x in IMG_RE.findall(ec.disp(s))]
    if any(not d['path'] for d in ds):
        return None
    return (canon(s), tuple(find(d['md5']) for d in ds))


def collect():
    flags, fp_of, qfp, qs, res = ec.load()
    pg = [g for g in ec.build_groups(flags, fp_of, qfp, qs, res) if g['pending'] > 0]
    groups = [g for g in pg if any('【IMG:' in ec.disp(a['a']) for a in g['answers'])]
    for g in groups:
        for a in g['answers']:
            for fn in IMG_RE.findall(ec.disp(a['a'])):
                info(fn)
    find, near = build_identity()
    out = []
    for g in groups:
        ds = [ec.disp(a['a']) for a in g['answers']]
        fs = [info(x) for x in IMG_RE.findall(' '.join(ds))]
        ks = [answer_key(a['a'], find) for a in g['answers']]
        missing = sum(1 for d in fs if not d['path'])
        same_txt = len({canon(x) for x in ds}) == 1
        same_key = all(k is not None for k in ks) and len(set(ks)) == 1
        kinds = Counter(d['kind'] for d in fs if d['kind'])
        has_img = [bool(IMG_RE.search(x)) for x in ds]

        if same_key:
            layer, action = 'A', 'dismiss（纯文件名差异，答案不动）'
            why = '所有答案的(去图文本骨架, 图内容身份序列)一致'
        elif missing:
            layer, action = 'C', '补资源后人工看图'
            why = '有 %d 个图文件找不到，无法比内容' % missing
        elif same_txt and any(k is not None for k in ks):
            layer, action = 'B', '人工看图：保留有公式图的一版'
            why = '去图文本骨架一致，但图身份/图数不同（多为文字版丢了公式图）'
        else:
            layer, action = 'C', '人工看图后 adopt 或 dismiss'
            why = '去图文本骨架本身不同，属真分歧/脏答案'

        if 'hide' in kinds and layer == 'A':
            action = 'dismiss（含 hide 水印图，剥掉后文本一致）'
        out.append({
            'fp': g['fp'], 'layer': layer, 'action': action, 'why': why,
            'pending': g['pending'], 'n': g['n'], 'rids': sorted(g['rids']),
            'answers': [{'raw': a['a'], 'votes': a['votes'], 'majority': a['majority'],
                         'rids': sorted(a['rids'])} for a in g['answers']],
            'same_txt': same_txt, 'same_key': same_key, 'missing': missing,
            'img_n': len(fs), 'kinds': dict(kinds),
            'near_pairs': len(near),
        })
    return out, near


def write_csv(rows):
    with open(OUT_CSV, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['层', '指纹fp', '建议动作', '判定理由', '待裁题', '组内题', '答案数',
                    '图引用数', '图分级', '缺失文件', '文本骨架相同', '图身份全同', '卷号',
                    '答案摘要(去图前)'])
        for r in rows:
            w.writerow([r['layer'], r['fp'], r['action'], r['why'], r['pending'], r['n'],
                        len(r['answers']), r['img_n'],
                        ','.join('%s:%d' % kv for kv in sorted(r['kinds'].items())),
                        r['missing'], int(r['same_txt']), int(r['same_key']),
                        ' '.join(map(str, r['rids'][:12])),
                        ' || '.join(ec.disp(a['raw'], 60) for a in r['answers'])])


def _ans_html(a):
    """把【IMG:…】渲染成可直接看到的图，文本原样保留。"""
    parts, last = [], 0
    s = ec.disp(a['raw'])
    for m in IMG_RE.finditer(s):
        parts.append(html.escape(s[last:m.start()]))
        d = info(m.group(1))
        if d['path']:
            rel = os.path.relpath(d['path'], DATA).replace('\\', '/')
            parts.append('<img class="ans-img" loading="lazy" src="%s" title="%s [%s %s]" alt="%s">'
                         % (html.escape(rel), html.escape(d['fn']), d['kind'], d['wh'],
                            html.escape(d['fn'])))
        else:
            parts.append('<span class="miss">[缺图 %s]</span>' % html.escape(d['fn']))
        last = m.end()
    parts.append(html.escape(s[last:]))
    body = ''.join(parts) or '<i>（空）</i>'
    tag = '<span class="tag maj">多数派</span>' if a['majority'] else '<span class="tag min">少数派</span>'
    return '<div class="ans">%s <b>%d 票</b> <span class="rid">卷 %s</span><div class="body">%s</div></div>' % (
        tag, a['votes'], ' '.join(map(str, a['rids'][:8])), body)


def write_html(rows, near):
    by = defaultdict(list)
    for r in rows:
        by[r['layer']].append(r)
    head = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>第④层 含图答案冲突 · 区分清单</title>
<style>
body{font:14px/1.6 -apple-system,"Microsoft YaHei",sans-serif;margin:24px auto;max-width:1100px;color:#222;background:#fff}
h1{font-size:22px} h2{font-size:17px;margin-top:32px;border-bottom:2px solid #eee;padding-bottom:6px}
.meta{color:#666;background:#f7f7f9;padding:12px 16px;border-radius:8px}
.g{border:1px solid #e3e3e8;border-radius:10px;margin:14px 0;padding:12px 16px}
.g.A{background:#f4fbf4;border-color:#bfe3bf} .g.B{background:#fffaf0;border-color:#f0d9a0}
.g.C{background:#fff6f6;border-color:#f0c4c4}
.hd{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.fp{font:12px monospace;color:#555;background:#fff;border:1px solid #ddd;padding:2px 6px;border-radius:4px}
.act{font-weight:600} .why{color:#777;font-size:12px}
.ans{border-top:1px dashed #ddd;padding:8px 0}
.tag{font-size:11px;padding:1px 6px;border-radius:4px}
.maj{background:#dff0d8;color:#27632a} .min{background:#f2f2f2;color:#666}
.rid{color:#999;font-size:12px}
.body{margin-top:4px;word-break:break-all}
.ans-img{max-height:120px;max-width:100pct;vertical-align:middle;border:1px solid #ddd;background:#fff;margin:2px}
.miss{color:#c00;background:#ffe8e8;padding:1px 4px;font-size:12px}
details>summary{cursor:pointer;color:#1a5fb4}
</style><h1>第④层 含图答案冲突 · 区分清单</h1>
<div class="meta">共 <b>__TOTAL__</b> 组，待裁题 <b>__PEND__</b>；图引用 <b>__IMG__</b> 次。
规则：文件名 <code>p&lt;卷号&gt;_&lt;序号&gt;.png</code> 只表示切图来源，<b>不代表图内容</b>；
按 <b>MD5 + dHash≤__DH__ 并查集</b> 定「图身份」，再比对 <b>去图文本骨架</b>。
裁决台：<a href="http://127.0.0.1:8000/qc/conflicts">/qc/conflicts</a>（教师登录后按指纹定位）。</div>
'''.replace('100pct', '100%')
    for k, v in [('__TOTAL__', len(rows)), ('__PEND__', sum(r['pending'] for r in rows)),
                 ('__IMG__', sum(r['img_n'] for r in rows)), ('__DH__', DHASH_MAX)]:
        head = head.replace(k, str(v))
    h = [head]
    desc = {'A': 'A 可判同图 — 可批量 dismiss', 'B': 'B 文本同图不同 — 保留有公式图的一版',
            'C': 'C 需人工 — 看图后 adopt / dismiss'}
    for layer in 'ABC':
        rs = by[layer]
        h.append('<h2>%s（%d 组 / 待裁 %d 题）</h2>' % (desc[layer], len(rs), sum(r['pending'] for r in rs)))
        for r in rs:
            h.append('<div class="g %s"><div class="hd"><span class="fp">%s</span>'
                     '<span class="act">%s</span><span class="why">%s</span>'
                     '<span class="why">待裁 %d / 组内 %d · 图 %d · %s</span></div>'
                     % (layer, r['fp'], html.escape(r['action']), html.escape(r['why']),
                        r['pending'], r['n'], r['img_n'],
                        html.escape(','.join('%s:%d' % kv for kv in sorted(r['kinds'].items())))))
            h.append('<details><summary>展开 %d 个答案（含原图）</summary>%s</details></div>'
                     % (len(r['answers']), ''.join(_ans_html(a) for a in r['answers'])))
    open(OUT_HTML, 'w', encoding='utf-8').write('\n'.join(h) + '</html>')


def main():
    rows, near = collect()
    print('含图冲突组 %d（待裁题 %d），图引用 %d 次 / 不同文件 %d'
          % (len(rows), sum(r['pending'] for r in rows),
             sum(r['img_n'] for r in rows), len(_cache)))
    kc = Counter()
    for r in rows:
        for k, v in r['kinds'].items():
            kc[k] += v
    print('图分级:', dict(kc))
    print('缺失文件:', sum(r['missing'] for r in rows), '| 视觉近似文件对:', len(near))
    for layer in 'ABC':
        rs = [r for r in rows if r['layer'] == layer]
        print('  %s 层: %d 组（待裁题 %d）' % (layer, len(rs), sum(r['pending'] for r in rs)))
    if '--brief' in sys.argv:
        return
    write_csv(rows)
    write_html(rows, near)
    print('写出:', OUT_CSV)
    print('写出:', OUT_HTML)


if __name__ == '__main__':
    main()
