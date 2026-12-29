# -*- coding: utf-8 -*-
r"""导出「答案冲突待裁决清单」：按卷分组，列出每个冲突指纹组的全部答案与票数。

只读，不写业务表。输出三份：
  data/ans_conflicts_pending.csv    逐题待裁决清单（598 行）
  data/ans_conflicts_by_volume.csv  按卷汇总（490 行）
  data/ans_conflicts_report.html    按卷分组的可视化完整清单（含组 × 答案明细）

用法：python tools\export_conflicts.py
"""
import csv
import html
import os
import re
import sys
import time
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db  # noqa: E402

OUT = os.path.join(ROOT, 'data')


def clean(s, n=0):
    s = re.sub(r'【IMG:[^}]*】', '[图]', s or '')
    s = re.sub(r'\s+', ' ', s).strip()
    return s[:n] if n else s


def disp(s, n=0):
    """展示用：只压空白，保留图片标记文本，避免不同答案看起来一样。"""
    s = re.sub(r'\s+', ' ', s or '').strip()
    return s[:n] if n else s


def is_pend(flags, q):
    """待裁 = 有标记且 active=1；已裁决的标记保留在清单里供核对。"""
    return q in flags and bool(flags[q]['active'])


def load():
    # ① 全部冲突标记（含已裁决，便于追溯核对；active=1 为待裁）
    flags = {}
    for r in db.qall("SELECT qid, rid, detail, active FROM quality_flags "
                     "WHERE flag='ans_conflict'"):
        flags[r['qid']] = dict(r)

    # ② 指纹 -> 组内全部在池题（与 volume_health.conflicts 同口径）
    fp_of = {}
    for r in db.qall('SELECT qid, fp FROM question_fp'):
        fp_of[r['qid']] = r['fp']
    pending_fps = {fp_of[q] for q in flags if q in fp_of}

    qids = set(flags) | set()
    qfp = defaultdict(list)
    for r in db.qall('SELECT qid, fp FROM question_fp'):
        if r['fp'] in pending_fps:
            qfp[r['fp']].append(r['qid'])
            qids.add(r['qid'])

    # ③ 题目 -> 卷/答案/题干
    qs = {}
    for i in range(0, len(qids), 800):
        chunk = list(qids)[i:i + 800]
        for r in db.qall('SELECT id, resource_id, answer, stem, qtype FROM questions '
                         'WHERE id IN (%s) AND has_answer=1 AND pickable=1' % ','.join('?' * len(chunk)),
                         tuple(chunk)):
            qs[r['id']] = dict(r)

    # ④ 卷信息
    rids = {v['resource_id'] for v in qs.values()} | {f['rid'] for f in flags.values()}
    res = {}
    for i in range(0, len(rids), 800):
        chunk = list(rids)[i:i + 800]
        for r in db.qall('SELECT id, name, subject, grade, category FROM resources '
                         'WHERE id IN (%s)' % ','.join('?' * len(chunk)), tuple(chunk)):
            res[r['id']] = dict(r)
    return flags, fp_of, qfp, qs, res


def build_groups(flags, fp_of, qfp, qs, res):
    """返回 [{fp, n, pending, answers:[{a,votes,majority,qids,rids,vols}], stem, vol_ids}]

    答案票数口径必须与 volume_health.conflicts / flag_answer_conflicts 一致：
    TRIM(COALESCE(answer,'')) 原始值，不做清洗——否则含不同图片标记的答案会被
    归一化成同一个，少数派题就找不到了。
    """
    def raw(r):
        # 对齐 SQLite TRIM(COALESCE(answer,''))：只去半角空格，不去 \n / \t
        return (r['answer'] or '').strip(' ')

    groups = []
    for fp, ids in qfp.items():
        rows = [(q, qs[q]) for q in ids if q in qs]
        if not rows:
            continue
        cnt = Counter(raw(r) for _, r in rows)
        if len(cnt) < 2:
            continue
        top = max(cnt.values())
        answers = []
        for a, votes in cnt.most_common():
            members = [(q, r) for q, r in rows if raw(r) == a]
            answers.append({
                'a': a, 'votes': votes, 'majority': votes >= top,
                'pending': sum(1 for q, _ in members if is_pend(flags, q)),
                'qids': [q for q, _ in members],
                'rids': sorted({r['resource_id'] for _, r in members}),
                'vols': sorted({clean((res.get(r['resource_id']) or {}).get('name') or
                                      ('卷%d' % r['resource_id']), 60)
                                for _, r in members}),
            })
        stem = clean(rows[0][1]['stem'], 110)
        groups.append({
            'fp': fp, 'n': len(rows), 'pending': sum(1 for q, _ in rows if is_pend(flags, q)),
            'answers': answers, 'stem': stem,
            'rids': sorted({r['resource_id'] for _, r in rows}),
            'subject': (res.get(rows[0][1]['resource_id']) or {}).get('subject') or '',
        })
    groups.sort(key=lambda g: (-g['pending'], -g['n']))
    return groups


def write_csv(flags, fp_of, groups, res):
    # ① 逐题待裁清单
    p = os.path.join(OUT, 'ans_conflicts_pending.csv')
    by_q = {}
    for g in groups:
        for ans in g['answers']:
            for q in ans['qids']:
                by_q[q] = (g, ans)
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['卷ID', '卷名', '学科', '年级', '状态', '待裁题ID', '指纹', '组内题数',
                    '待裁答案', '该答案票数', '多数派答案', '多数派票数',
                    '组内全部答案(答案|票数|待裁数)', '题干摘要'])
        for q, fl in sorted(flags.items(), key=lambda kv: (kv[1]['rid'], kv[0])):
            g, ans = by_q.get(q, (None, None))
            r = res.get(fl['rid']) or {}
            maj = next((x for x in g['answers'] if x['majority']), None) if g else None
            allans = ' ; '.join('%s|%d票|待裁%d' % (disp(x['a'], 80), x['votes'], x['pending'])
                                for x in g['answers']) if g else ''
            w.writerow([fl['rid'], r.get('name') or '', r.get('subject') or '',
                        r.get('grade') or '', '待裁' if fl['active'] else '已裁决',
                        q, g['fp'] if g else fp_of.get(q, ''),
                        g['n'] if g else 0, ans['a'] if ans else '',
                        ans['votes'] if ans else 0, maj['a'] if maj else '',
                        maj['votes'] if maj else 0, allans, g['stem'] if g else ''])

    # ② 按卷汇总（主轴：待裁题所在卷）
    p2 = os.path.join(OUT, 'ans_conflicts_by_volume.csv')
    vol = defaultdict(lambda: {'groups': 0, 'pending': 0, 'detail': []})
    for g in groups:
        mine_by_vol = defaultdict(list)
        for a in g['answers']:
            for q in a['qids']:
                if is_pend(flags, q):
                    mine_by_vol[flags[q]['rid']].append((a, q))
        for rid, pairs in mine_by_vol.items():
            v = vol[rid]
            v['groups'] += 1
            v['pending'] += len(pairs)
            mine_ans = {a['a'] for a, _ in pairs}
            parts = []
            for a in g['answers']:
                tag = ',多数派' if a['majority'] else ',待裁'
                if a['a'] in mine_ans:
                    tag += ',本卷'
                parts.append('%s(%d票%s)' % (disp(a['a'], 50), a['votes'], tag))
            v['detail'].append('[%s] %s' % (g['fp'][:10], ' / '.join(parts)))
    with open(p2, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['卷ID', '卷名', '学科', '年级', '类别', '涉及冲突组数', '待裁题数', '答案分歧明细'])
        for rid, v in sorted(vol.items(), key=lambda kv: (-kv[1]['pending'], -kv[1]['groups'])):
            r = res.get(rid) or {}
            w.writerow([rid, r.get('name') or '', r.get('subject') or '', r.get('grade') or '',
                        r.get('category') or '', v['groups'], v['pending'],
                        ' ; '.join(v['detail'][:12])])
    return p, p2


def write_html(groups, flags, res):
    # 按卷归组：主轴是「待裁题所在的卷」，一组若多个卷都有待裁题则出现在多个卷下
    by_vol = defaultdict(list)
    for g in groups:
        pend_rids = {flags[q]['rid'] for q in
                     (q for a in g['answers'] for q in a['qids']) if is_pend(flags, q)}
        for rid in pend_rids:
            by_vol[rid].append(g)
    order = sorted(by_vol, key=lambda r: (-sum(g['pending'] for g in by_vol[r]),
                                         -len(by_vol[r])))

    def esc(s):
        return html.escape(str(s or ''))

    cards = []
    for idx, rid in enumerate(order):
        gs = by_vol[rid]
        r = res.get(rid) or {}
        pend = sum(g['pending'] for g in gs)
        blocks = []
        for g in gs:
            rows = []
            for a in g['answers']:
                tag = 'majority' if a['majority'] else 'pending'
                badge = '<span class="tag maj">多数派</span>' if a['majority'] else \
                        '<span class="tag pend">待裁决</span>'
                rows.append(
                    '<tr class="%s"><td class="ans">%s</td><td class="num">%d</td>'
                    '<td>%s</td><td class="qid">%s</td><td class="vol">%s</td></tr>' % (
                        tag, esc(disp(a['a'], 240)) or '<i>(空答案)</i>', a['votes'], badge,
                        esc(', '.join(str(q) for q in a['qids'])),
                        esc(' / '.join(a['vols'][:3]) + ('…' if len(a['vols']) > 3 else ''))))
            blocks.append(
                '<div class="grp"><div class="gh"><span class="fp">指纹 %s</span>'
                '<span class="meta">%d 题 · 待裁 %d 题 · %s</span></div>'
                '<div class="stem">%s</div>'
                '<table class="at"><thead><tr><th>答案</th><th>票数</th><th>判定</th>'
                '<th>题号</th><th>所在卷</th></tr></thead><tbody>%s</tbody></table></div>' % (
                    esc(g['fp']), g['n'], g['pending'], esc(g['subject']),
                    esc(g['stem']) or '<i>（题干为空）</i>', ''.join(rows)))
        cards.append(
            '<details class="vol" %s><summary><span class="vn">%s</span>'
            '<span class="vmeta">卷 %s · %s · %s</span>'
            '<span class="badge g">%d 组</span><span class="badge p">%d 题待裁</span></summary>'
            '<div class="body">%s</div></details>' % (
                'open' if idx < 5 else '', esc((r.get('name') or '（卷名缺失）')[:70]),
                rid, esc(r.get('subject') or '-'), esc(r.get('grade') or '-'),
                len(gs), pend, ''.join(blocks)))

    doc = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>答案冲突待裁决清单 · 按卷分组</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:24px;background:#f5f7fb;color:#1c2536;
 font:14px/1.6 -apple-system,"Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto}
h1{font-size:22px;margin:0 0 6px}.sub{color:#66738c;font-size:13px;margin-bottom:18px}
.kpis{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:18px}
.kpi{background:#fff;border:1px solid #e2e8f2;border-radius:12px;padding:12px 18px;min-width:132px}
.kpi b{display:block;font-size:22px;color:#2b5bd7}.kpi span{font-size:12px;color:#66738c}
.tools{display:flex;gap:10px;margin-bottom:14px;flex-wrap:wrap}
#kw{flex:1;min-width:220px;padding:9px 12px;border:1px solid #d6dfee;border-radius:9px;font-size:14px}
.btn{padding:9px 14px;border:1px solid #d6dfee;background:#fff;border-radius:9px;cursor:pointer;font-size:13px}
.vol{background:#fff;border:1px solid #e2e8f2;border-radius:12px;margin-bottom:10px;overflow:hidden}
.vol>summary{cursor:pointer;padding:12px 16px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;list-style:none}
.vol>summary::-webkit-details-marker{display:none}
.vol>summary:hover{background:#fafcff}
.vn{font-weight:600;flex:1;min-width:240px}.vmeta{color:#66738c;font-size:12px}
.badge{font-size:12px;padding:2px 9px;border-radius:20px;white-space:nowrap}
.badge.g{background:#eef3ff;color:#2b5bd7}.badge.p{background:#fff1e8;color:#c05a12}
.body{padding:0 16px 14px;border-top:1px solid #eef2f8}
.grp{margin-top:14px;border:1px solid #e8edf5;border-radius:10px;padding:12px}
.gh{display:flex;gap:12px;align-items:center;font-size:12px;color:#66738c;margin-bottom:6px}
.fp{font-family:Consolas,monospace;background:#eef3ff;color:#2b5bd7;padding:2px 8px;border-radius:6px}
.stem{color:#3b4761;font-size:13px;margin-bottom:10px;word-break:break-all}
.at{width:100%;border-collapse:collapse;font-size:13px}
.at th{text-align:left;background:#f5f8fd;color:#55627d;font-weight:600;padding:7px 9px;border-bottom:1px solid #e8edf5}
.at td{padding:7px 9px;border-bottom:1px solid #f0f3f9;vertical-align:top}
.at tr:last-child td{border-bottom:0}.at tr.pending{background:#fffaf5}
.ans{max-width:410px;word-break:break-all}.num{width:52px}.qid{max-width:210px;font-family:Consolas,monospace;font-size:12px;color:#66738c;word-break:break-all}
.vol{max-width:210px;font-size:12px;color:#66738c}
.tag{font-size:11px;padding:2px 7px;border-radius:5px;white-space:nowrap}
.tag.maj{background:#e8f6ee;color:#187a45}.tag.pend{background:#ffe9d6;color:#b45309}
.note{background:#fff8e8;border:1px solid #f3e0b5;border-radius:10px;padding:12px 16px;font-size:13px;margin-bottom:16px}
</style></head><body><div class="wrap">
<h1>答案冲突待裁决清单</h1>
<div class="sub">按卷分组 · 生成于 @@TIME@@ · 口径：同指纹在池题答案不一致，少数派标 ans_conflict（sev=2，未出池、未改答案）</div>
<div class="kpis"><div class="kpi"><b>@@PENDING@@</b><span>待裁决题</span></div>
<div class="kpi"><b>@@GROUPS@@</b><span>冲突指纹组</span></div>
<div class="kpi"><b>@@RESOLVED@@</b><span>已裁决题</span></div>
<div class="kpi"><b>@@VOLS@@</b><span>涉及卷</span></div>
<div class="kpi"><b>@@TOTAL@@</b><span>组内总题数</span></div></div>
<div class="note">判定口径：同一指纹下票数最高的答案标为「多数派」（并列时均为多数派），其余为「待裁决」。
清单含已裁决记录（active=0）以便追溯，仅供人工拍板，未自动改写任何答案。裁决入口：质检总览 →「去裁决答案冲突」。</div>
<div class="tools"><input id="kw" placeholder="输入卷名、卷号、指纹或答案关键词过滤…">
<button class="btn" onclick="allOpen(1)">全部展开</button>
<button class="btn" onclick="allOpen(0)">全部收起</button></div>
<div id="list">@@CARDS@@</div>
</div><script>
function allOpen(v){document.querySelectorAll('details.vol').forEach(function(d){d.open=!!v})}
var kw=document.getElementById('kw');
kw.addEventListener('input',function(){var s=this.value.trim().toLowerCase();
 document.querySelectorAll('details.vol').forEach(function(d){
  var t=d.textContent.toLowerCase(); var hit=!s||t.indexOf(s)>=0;
  d.style.display=hit?'':'none'; if(s&&hit)d.open=true;});});
</script></body></html>"""
    for k, v in [('@@TIME@@', time.strftime('%Y-%m-%d %H:%M')),
                 ('@@PENDING@@', str(sum(1 for f in flags.values() if f['active']))),
                 ('@@RESOLVED@@', str(sum(1 for f in flags.values() if not f['active']))), ('@@GROUPS@@', str(len(groups))),
                 ('@@VOLS@@', str(len(order))), ('@@TOTAL@@', str(sum(g['n'] for g in groups))),
                 ('@@CARDS@@', ''.join(cards))]:
        doc = doc.replace(k, v)
    p = os.path.join(OUT, 'ans_conflicts_report.html')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(doc)
    return p


def main():
    flags, fp_of, qfp, qs, res = load()
    groups = build_groups(flags, fp_of, qfp, qs, res)
    p1, p2 = write_csv(flags, fp_of, groups, res)
    p3 = write_html(groups, flags, res)
    npend = sum(1 for f in flags.values() if f['active'])
    nvols = len({flags[q]['rid'] for q in flags if is_pend(flags, q)})
    print('标记 %d（待裁 %d / 已裁决 %d），冲突组 %d，待裁题所在卷 %d' %
          (len(flags), npend, len(flags) - npend, len(groups), nvols))
    print('导出：%s' % p1)
    print('导出：%s' % p2)
    print('导出：%s' % p3)


if __name__ == '__main__':
    main()
