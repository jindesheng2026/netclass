# -*- coding: utf-8 -*-
"""扩样本：分层抽 600 卷（学生版/教师版各 300，取极端答案率降低标签噪声）
python tools/_d11_big.py
输出 data/export/D11_大样本特征_20261210.csv（缓存 _d11_ctx2）
"""
import os, re, csv, sys, random, shutil, sqlite3, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
OUT = os.path.join(BASE, 'data', 'export')
CTX = os.path.join(OUT, '_d11_ctx2')
os.makedirs(CTX, exist_ok=True)
random.seed(20261211)
IMG = re.compile(r'【IMG:[^】]*】')
QNUM = re.compile(r'(?m)^\s*(\d{1,3})\s*[．.、,)）]')
OPT = re.compile(r'[A-DＡ-Ｄ]\s*[．.、)）]')
ANS_SEC = re.compile(r'(?m)^\s*(参考答案|答案|答案与解析|答案及解析|参考答案与解析)\s*$')
ANS_IN = re.compile(r'（答案）|【答案】|答案\s*[:：]')
ANA_IN = re.compile(r'【解析】|【分析】|【详解】|解析\s*[:：]|分析\s*[:：]|解\s*[:：]|解答\s*[:：]')
SOLVE = re.compile(r'(?m)^\s*解\s*[:：]')

d10 = list(csv.DictReader(open(os.path.join(OUT, 'D10_卷三分类_20261210.csv'), encoding='utf-8-sig')))
cli = {'学生版': [], '教师版': []}
for r in d10:
    if int(r['实际题数'] or 0) < 10 or r['学科'] != '数学':
        continue
    rate, ar = float(r['答案率'] or 0), float(r['解析率'] or 0)
    if r['分类'] == '学生版' and rate < 0.15:
        cli['学生版'].append(r)
    elif r['分类'].startswith('教师版') and rate > 0.85 and ar > 0.3:
        cli['教师版'].append(r)
print('候选：学生 %d / 教师 %d' % (len(cli['学生版']), len(cli['教师版'])))
CON = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
paths = dict(CON.execute('SELECT id,path FROM resources').fetchall())


def text_of(rid):
    f = os.path.join(CTX, '%d.txt' % rid)
    if os.path.exists(f):
        return open(f, encoding='utf-8').read()
    p = paths.get(rid)
    if not p or not os.path.exists(p):
        return None
    TMP = os.path.join(OUT, '_d11_tmp2')
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP, exist_ok=True)
    try:
        import textkit
        lines, _ = textkit.extract_text_lines(p, TMP, 'b%d' % rid)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    t = IMG.sub(' ', '\n'.join(lines))
    open(f, 'w', encoding='utf-8').write(t)
    return t


rows = []
N = 300
for cls, y in (('学生版', 0), ('教师版', 1)):
    cand = cli[cls]
    random.shuffle(cand)
    got = 0
    for r in cand:
        if got >= N:
            break
        rid = int(r['rid'])
        t = text_of(rid)
        if not t or len(t) < 400:
            continue
        nchar = len(t)
        lines = [x.strip() for x in t.split('\n') if x.strip()]
        nums = [int(x) for x in QNUM.findall(t)]
        qu = len(set(nums)) or 1
        opt = len(OPT.findall(t))
        short = sum(1 for x in lines if len(x) < 12)
        rows.append({
            'rid': rid, 'name': (r['卷名'] or '')[:40], 'y': y,
            'q_uniq': qu,
            'dup_ratio': round(1 - qu / max(len(nums), 1), 3),
            'opt_per1k': round(opt / (nchar / 1000), 2),
            'ans_sec': len(ANS_SEC.findall(t)),
            'ans_in': len(ANS_IN.findall(t)),
            'ana_in': len(ANA_IN.findall(t)),
            'solve': len(SOLVE.findall(t)),
            'char_per_q': int(nchar / qu),
            'short_ratio': round(short / max(len(lines), 1), 3),
            'rate': float(r['答案率']), 'aratio': float(r['解析率']),
        })
        got += 1
        if got % 50 == 0:
            print('%s %d' % (cls, got), flush=True)
wp = os.path.join(OUT, 'D11_大样本特征_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print('样本 %d（学生 %d / 教师 %d）-> %s' % (len(rows), sum(1 for x in rows if x['y'] == 0),
      sum(1 for x in rows if x['y'] == 1), wp))
CON.close()
