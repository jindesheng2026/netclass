# -*- coding: utf-8 -*-
"""三分类器：增强特征 + 单特征区分力
python tools/_d11_feat2.py
缓存 data/export/_d11_ctx/<rid>.txt；输出 D11_特征_20261210.csv
"""
import os, re, csv, sys, shutil, sqlite3, statistics
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
OUT = os.path.join(BASE, 'data', 'export')
CTX = os.path.join(OUT, '_d11_ctx')
os.makedirs(CTX, exist_ok=True)
IMG = re.compile(r'【IMG:[^】]*】')
QNUM = re.compile(r'(?m)^\s*(\d{1,3})\s*[．.、,)）]')
OPT = re.compile(r'[A-DＡ-Ｄ]\s*[．.、)）]')
ANS_SEC = re.compile(r'(?m)^\s*(参考答案|答案|答案与解析|答案及解析|参考答案与解析)\s*$')
ANS_IN = re.compile(r'（答案）|【答案】|答案\s*[:：]')
ANA_IN = re.compile(r'【解析】|【分析】|【详解】|解析\s*[:：]|分析\s*[:：]|解\s*[:：]|解答\s*[:：]')
SOLVE = re.compile(r'(?m)^\s*解\s*[:：]')
d9e = list(csv.DictReader(open(os.path.join(OUT, 'D9E_200卷对照汇总.csv'), encoding='utf-8-sig')))
samp = [r for r in d9e if r['verdict'] in ('建议换新', '新解析丢题-需人工')]
d10 = {r['rid']: r for r in csv.DictReader(open(os.path.join(OUT, 'D10_卷三分类_20261210.csv'), encoding='utf-8-sig'))}
CON = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
paths = dict(CON.execute('SELECT id,path FROM resources').fetchall())


def text_of(rid):
    f = os.path.join(CTX, '%d.txt' % rid)
    if os.path.exists(f):
        return open(f, encoding='utf-8').read()
    p = paths.get(rid)
    if not p or not os.path.exists(p):
        return None
    TMP = os.path.join(OUT, '_d11_tmp')
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP, exist_ok=True)
    try:
        import textkit
        lines, _ = textkit.extract_text_lines(p, TMP, 'h%d' % rid)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    t = IMG.sub(' ', '\n'.join(lines))
    open(f, 'w', encoding='utf-8').write(t)
    return t


rows = []
for r in samp:
    rid = int(r['rid'])
    t = text_of(rid)
    if not t:
        continue
    nchar = max(len(t), 1)
    lines = [x.strip() for x in t.split('\n') if x.strip()]
    nline = max(len(lines), 1)
    nums = [int(x) for x in QNUM.findall(t)]
    qn = len(nums) or 1
    qu = len(set(nums)) or 1
    opt = len(OPT.findall(t))
    short = sum(1 for x in lines if len(x) < 12)
    d = d10.get(str(rid), {})
    cls4 = d.get('分类', '')
    rows.append({
        'rid': rid, 'name': (r['name'] or '')[:46], 'verdict': r['verdict'],
        'cls_lib': cls4, 'y': 0 if cls4 == '学生版' else 1,
        'q_uniq': qu,
        'dup_ratio': round(1 - qu / qn, 3),
        'q_per1k': round(qn / (nchar / 1000), 2),
        'opt_per1k': round(opt / (nchar / 1000), 2),
        'opt_ratio': round(opt / qu, 2),
        'ans_sec': len(ANS_SEC.findall(t)),
        'ans_in': len(ANS_IN.findall(t)),
        'ana_in': len(ANA_IN.findall(t)),
        'solve': len(SOLVE.findall(t)),
        'ans_per_q': round((len(ANS_IN.findall(t)) + len(SOLVE.findall(t))) / qu, 2),
        'char_per_q': int(nchar / qu),
        'short_ratio': round(short / nline, 3),
        'qc': int(d.get('实际题数') or 0),
        'rate': float(d.get('答案率') or 0),
    })

wp = os.path.join(OUT, 'D11_特征_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

FEATS = ['q_uniq', 'dup_ratio', 'q_per1k', 'opt_per1k', 'opt_ratio', 'ans_sec', 'ans_in', 'ana_in', 'solve', 'ans_per_q', 'char_per_q', 'short_ratio']
print('样本 %d（学生 %d / 教师 %d）' % (len(rows), sum(1 for x in rows if x['y'] == 0), sum(1 for x in rows if x['y'] == 1)))
print('\n单特征区分力（阈值扫描的最佳准确率）：')
for f in FEATS:
    vals = sorted(set(float(x[f]) for x in rows))
    best = (0, None)
    for th in vals:
        for rev in (0, 1):
            acc = sum(1 for x in rows if (float(x[f]) >= th) != bool(rev) and x['y'] == 1) + \
                  sum(1 for x in rows if (float(x[f]) >= th) == bool(rev) and x['y'] == 0)
            a = acc / len(rows)
            if a > best[0]:
                best = (a, th, '>=' if not rev else '<')
    s = [float(x[f]) for x in rows if x['y'] == 0]
    t = [float(x[f]) for x in rows if x['y'] == 1]
    print('  %-11s 学生 %-7s 教师 %-7s | 最佳 %.1f%% (%s %s)'
          % (f, round(statistics.mean(s), 2), round(statistics.mean(t), 2), best[0] * 100, best[2], best[1]))
print('写出', wp)
CON.close()
