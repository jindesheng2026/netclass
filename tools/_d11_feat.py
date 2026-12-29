# -*- coding: utf-8 -*-
"""三分类器样本特征抽取：D9E 的 32 卷丢题 + 47 卷换新
python tools/_d11_feat.py
输出 data/export/D11_特征样本_20261210.csv
"""
import os, re, csv, sys, json, shutil, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, 'tools'))
import textkit
OUT = os.path.join(BASE, 'data', 'export')
TMP = os.path.join(OUT, '_d11_tmp')

# 样本
d9e = list(csv.DictReader(open(os.path.join(OUT, 'D9E_200卷对照汇总.csv'), encoding='utf-8-sig')))
samp = [r for r in d9e if r['verdict'] in ('建议换新', '新解析丢题-需人工')]
d10 = {r['rid']: r for r in csv.DictReader(open(os.path.join(OUT, 'D10_卷三分类_20261210.csv'), encoding='utf-8-sig'))}

IMG = re.compile(r'【IMG:[^】]*】')
QNUM_LINE = re.compile(r'(?m)^\s*(\d{1,3})\s*[．.、,)）]\s')
QNUM_PAREN = re.compile(r'（\s*\d{1,2}\s*）')
OPT = re.compile(r'[A-DＡ-Ｄ]\s*[．.、)）]')
ANS_T = re.compile(r'参考答案|答案与解析|答案及解析|【答案】|答案\s*[:：]|【解析】|解析\s*[:：]|解答\s*[:：]|详解')
ANA_T = re.compile(r'解析|解答|分析|思路点拨|点评')
CON = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = CON.cursor()
paths = dict(cur.execute('SELECT id,path FROM resources').fetchall())

rows = []
for r in samp:
    rid = int(r['rid'])
    p = paths.get(rid)
    if not p or not os.path.exists(p):
        continue
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(p, TMP, 'f%d' % rid)
    except Exception as e:
        print('skip', rid, str(e)[:50]); continue
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    t = IMG.sub(' ', '\n'.join(lines))
    nchar = max(len(t), 1)
    k = nchar / 1000.0
    qn = len(QNUM_LINE.findall(t)) + len(QNUM_PAREN.findall(t))
    opt = len(OPT.findall(t))
    ans = len(ANS_T.findall(t))
    ana = len(ANA_T.findall(t))
    d = d10.get(str(rid), {})
    cls4 = d.get('分类', '')
    cls3 = '答案册' if cls4 == '答案册' else ('学生版' if cls4 == '学生版' else '教师版')
    rows.append({
        'rid': rid, 'name': (r['name'] or '')[:50], 'verdict': r['verdict'],
        'cls_lib': cls4, 'cls3': cls3,
        'chars': nchar, 'qnum': qn, 'qnum_d': round(qn / k, 2),
        'opt': opt, 'opt_d': round(opt / k, 2),
        'ans_hit': ans, 'ana_hit': ana, 'ans_d': round(ans / k, 2),
        'rate': d.get('答案率', ''), 'aratio': d.get('解析率', ''), 'qc': d.get('实际题数', ''),
    })

wp = os.path.join(OUT, 'D11_特征样本_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print('样本 %d 卷（丢题 %d / 换新 %d）' % (len(rows),
      sum(1 for x in rows if x['verdict'] == '新解析丢题-需人工'), sum(1 for x in rows if x['verdict'] == '建议换新')))
import collections
print('标签分布', dict(collections.Counter(x['cls3'] for x in rows)))
for c in ('学生版', '教师版'):
    sub = [x for x in rows if x['cls3'] == c]
    if not sub:
        continue
    avg = lambda f: round(sum(float(x[f]) for x in sub) / len(sub), 2)
    print('  %-4s n=%-3d 题号密度 %-6s 选项密度 %-6s 答案命中 %-5s 解析命中 %-5s 答案率 %s'
          % (c, len(sub), avg('qnum_d'), avg('opt_d'), avg('ans_hit'), avg('ana_hit'), avg('rate')))
print('写出', wp)
CON.close()
