# -*- coding: utf-8 -*-
"""D412 卷级对账 + 顺序绑定（只读）
思路：解析版一题一【答案】、按题号顺序出现 → 第 k 个【答案】对第 k 道题。
只在「内联答案数 == 库题数」的卷上做顺序绑定（数量不等就说明有题没有内联答案或多空，绑不上，不判）。
输出：data/export/顺序绑定对账_<ts>.json / .md
"""
import os, sys, re, json, glob, time, sqlite3, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _e15_truth import norm, pick_answer
from _e15_norm import canon

CACHE_DIR = os.path.join('data', 'export', '_e17_lines')
STOP = ('【分析】', '【解析】', '【详解】', '【点睛】', '【解答】', '【点评】', '【答案】',
        '【变式', '【例', '【题型', '【小问')


def split_answers(text):
    """按出现顺序切出所有【答案】的内容"""
    out = []
    for piece in text.split('【答案】')[1:]:
        body = piece
        for k in STOP:
            if k == '【答案】':
                continue
            p = body.find(k)
            if p >= 0:
                body = body[:p]
        body = re.sub(r'[ \t]+', ' ', body).strip(' \u3000:：;；,，\n')
        lines = [l.strip() for l in body.split('\n')]
        while lines and (not lines[-1] or re.fullmatch(r'-?\d{1,4}', lines[-1])):
            lines.pop()
        b = '\n'.join(lines).strip()
        out.append(b[:300])
    return out


IMG = re.compile(r'【IMG:[^】]*】')


def strip_img(s):
    return IMG.sub('', s or '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--min-gap', type=int, default=3)
    ap.add_argument('--rids', nargs='*', type=int)
    a = ap.parse_args()
    conn = sqlite3.connect(os.path.join('data', 'app.db'))
    conn.execute('PRAGMA busy_timeout=900000')

    vols = []
    for f in glob.glob(os.path.join(CACHE_DIR, '*.json')):
        rid = int(os.path.basename(f)[:-5])
        lines = json.load(open(f, encoding='utf-8'))
        text = '\n'.join(lines)
        n_inl = text.count('【答案】')
        if n_inl == 0:
            continue
        qs = conn.execute('SELECT id,seq,src_seq,stem,answer,qtype FROM questions '
                          'WHERE resource_id=? ORDER BY seq', (rid,)).fetchall()
        if not qs:
            continue
        hasa = sum(1 for q in qs if (q[4] or '').strip())
        gap = n_inl - hasa
        vols.append(dict(rid=rid, name=conn.execute('SELECT name FROM resources WHERE id=?',
                                                    (rid,)).fetchone()[0],
                         n_inl=n_inl, nq=len(qs), hasa=hasa, gap=gap,
                         empty=len(qs) - hasa, text=text, qs=qs))
    if a.rids:
        vols = [v for v in vols if v['rid'] in set(a.rids)]
    cand = [v for v in vols if v['gap'] >= a.min_gap]
    print('有内联答案卷 %d，缺口≥%d 的卷 %d' % (len(vols), a.min_gap, len(cand)))

    out, agg = [], dict(vol=0, bindable=0, unaligned=0, q=0, same=0, imgsame=0, libempty_fill=0,
                        diff=0, boxempty=0)
    samples = []
    for v in cand:
        ans = split_answers(v['text'])
        n_inl = len(ans)
        qs = v['qs']
        rec = dict(rid=v['rid'], name=v['name'], n_inl=n_inl, nq=len(qs), hasa=v['hasa'],
                   gap=v['gap'], items=[])
        agg['vol'] += 1
        if n_inl == len(qs):
            agg['bindable'] += 1
            for k, q in enumerate(qs):
                agg['q'] += 1
                lib = (q[4] or '').strip()
                tru = ans[k]
                if not tru:
                    agg['boxempty'] += 1
                    rec['items'].append(dict(qid=q[0], seq=q[2], kind='原卷第k个答案为空', lib=lib[:60]))
                    continue
                if norm(lib) == norm(tru) or canon(lib) == canon(tru):
                    agg['same'] += 1
                elif canon(strip_img(lib)) == canon(strip_img(tru)):
                    # 只有公式图引用不同（wmf→png、图号不同），文字一模一样：不是错位
                    agg['imgsame'] += 1
                    rec['items'].append(dict(qid=q[0], seq=q[2], kind='仅图引用不同',
                                             lib=lib[:60], truth=tru[:60]))
                elif not strip_img(lib).strip():
                    # 库里只剩图/符号，原卷有文字答案 → 也可补
                    agg['libempty_fill'] += 1
                    rec['items'].append(dict(qid=q[0], seq=q[2], kind='库仅图·原卷有文字=可补',
                                             truth=tru[:80], stem=(q[3] or '')[:50]))
                elif not lib:
                    agg['libempty_fill'] += 1
                    rec['items'].append(dict(qid=q[0], seq=q[2], kind='库空·原卷有答案=可补',
                                             truth=tru[:80], stem=(q[3] or '')[:50]))
                else:
                    agg['diff'] += 1
                    rec['items'].append(dict(qid=q[0], seq=q[2], kind='库≠原卷第k个',
                                             lib=lib[:60], truth=tru[:60], stem=(q[3] or '')[:50]))
                    if len(samples) < 12:
                        samples.append((v['rid'], q[2], lib[:40], tru[:40], (q[3] or '')[:34]))
        else:
            agg['unaligned'] += 1
        out.append(rec)

    ts = time.strftime('%Y%m%d_%H%M')
    fp = os.path.join('data', 'export', '顺序绑定对账_%s.json' % ts)
    json.dump(dict(at=ts, agg=agg, vols=out), open(fp, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    md = ['# 顺序绑定对账（D412 只读）%s' % ts, '',
          '- 缺口≥%d 的卷：%d' % (a.min_gap, agg['vol']),
          '- 其中「内联答案数 == 库题数」可顺序绑定：%d 卷（%d 题）' % (agg['bindable'], agg['q']),
          '- 数量不等、绑不上（不判）：%d 卷' % agg['unaligned'], '',
          '| 绑得上的逐题结论 | 题数 |', '|---|---|',
          '| 与库一致（含 canon 归一化） | %d |' % agg['same'],
          '| 仅公式图引用不同（文字一致） | %d |' % agg.get('imgsame',0),
          '| **库空·原卷有答案（可补）** | %d |' % agg['libempty_fill'],
          '| **库≠原卷第k个（真错位）** | %d |' % agg['diff'],
          '| 原卷第k个为空 | %d |' % agg['boxempty'], '',
          '## 真错位样例', '']
    for rid, seq, lib, tru, stem in samples:
        md.append('- 卷%s 题%s：库=`%s` / 原卷=`%s`｜%s' % (rid, seq, lib, tru, stem))
    fpm = os.path.join('data', 'export', '顺序绑定对账_%s.md' % ts)
    open(fpm, 'w', encoding='utf-8').write('\n'.join(md))
    print(json.dumps(agg, ensure_ascii=False))
    print('→', fp)
    print('→', fpm)


if __name__ == '__main__':
    main()
