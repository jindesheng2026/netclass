# -*- coding: utf-8 -*-
"""按“节”给数学题挂知识点（kp）——关键词打分版，默认干跑。

kp_seed.json 是**人教版**节序（1.1 正数和负数 / 1.2 有理数 / 1.3 有理数的加减法…），
所以：
  - 节号（X.Y）只在“人教版”卷上采信；其它版本节号含义不同，一律不用节号。
  - 主判据改成 keywords 打分：卷名+unit 里命中的关键词，按 kp 聚合，
    最高分唯一且领先次高才挂；平局/无命中一律不挂，进待核清单。

用法：
    python tools\build_kp_section.py             # 干跑
    python tools\build_kp_section.py --run       # 写库
    python tools\build_kp_section.py --sample 30 # 干跑并打印 30 条抽样
"""
import io
import json
import os
import re
import sqlite3
import sys
import csv
import collections

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE, 'data', 'app.db')
SEED = os.path.join(BASE, 'data', 'kp_seed.json')
OUT = os.path.join(BASE, 'data', 'export')

VOLS = {'七年级': ('七上', '七下'), '八年级': ('八上', '八下'), '九年级': ('九上', '九下')}
SEC_RE = re.compile(r'(?<![\d.])(\d{1,2})[.．](\d{1,2})(?![\d.])')


def load_seed():
    rows = json.load(io.open(SEED, encoding='utf-8'))
    by_vol = collections.defaultdict(list)      # vol -> [(section, kp, keywords)]
    for r in rows:
        by_vol[r['vol']].append((r['section'], r['kp'], [k for k in (r.get('keywords') or []) if k]))
    return by_vol


def vol_of(grade, term, name):
    g = (grade or '').strip()
    if g not in VOLS:
        return None
    up, dn = VOLS[g]
    t = (term or '') + (name or '')
    if '上' in (term or '') or '第一学期' in t:
        return up
    if '下' in (term or '') or '第二学期' in t:
        return dn
    return None


def kw_hit(kw, text):
    """关键词命中：'有理数+整数' 要求两词都出现；单关键词直接包含判断。"""
    parts = [p for p in re.split(r'[+＋]', kw) if p]
    return bool(parts) and all(p in text for p in parts)


def score(text, cands, sec_hint=None):
    """返回 [(score, kp, section)] 降序。"""
    sc = collections.defaultdict(int)
    secs = {}
    for section, kp, kws in cands:
        n = sum(1 for k in kws if kw_hit(k, text))
        if n:
            sc[kp] += n
            secs[kp] = section
    out = [(v, k, secs[k]) for k, v in sc.items()]
    if sec_hint:
        for i, (v, k, s) in enumerate(out):
            if s == sec_hint:
                out[i] = (v + 2, k, s)     # 人教卷 + 节号吻合，加权
    out.sort(reverse=True)
    return out


def main():
    run = '--run' in sys.argv
    sample = 0
    if '--sample' in sys.argv:
        try:
            sample = int(sys.argv[sys.argv.index('--sample') + 1])
        except Exception:
            sample = 20
    by_vol = load_seed()
    c = sqlite3.connect(DB, timeout=180)
    c.text_factory = str
    cur = c.cursor()
    res = cur.execute("""SELECT id,name,unit,grade,book_term,edition,question_count
                         FROM resources WHERE subject='数学' AND coalesce(question_count,0)>0""").fetchall()
    print('数学有题卷', len(res))

    hit, tie, miss = [], [], []
    for rid, name, unit, grade, term, edition, qn in res:
        text = (name or '') + ' ' + (unit or '')
        vol = vol_of(grade, term, name)
        if not vol:
            miss.append((rid, name, '', qn, '册未知'))
            continue
        sec_hint = None
        if edition and '人教' in edition:
            m = SEC_RE.search(text)
            if m:
                sec_hint = m.group(1) + '.' + m.group(2)
        sc = score(text, by_vol.get(vol, []), sec_hint)
        if not sc:
            miss.append((rid, name, vol, qn, '无关键词'))
            continue
        if len(sc) > 1 and sc[0][0] == sc[1][0]:
            tie.append((rid, name, vol, sc[0][1], '|'.join(k for _, k, _ in sc[:3]), qn, '同分'))
            continue
        if len(sc) > 1 and sc[0][0] - sc[1][0] < 1:
            tie.append((rid, name, vol, sc[0][1], sc[1][1], qn, '不领先'))
            continue
        hit.append((rid, name, vol, sc[0][2], sc[0][1], qn, 'kw%d' % sc[0][0]))

    print('=== 结果')
    print(' 命中  卷 %6d  题 %7d' % (len(hit), sum(x[5] or 0 for x in hit)))
    print(' 待核  卷 %6d  题 %7d' % (len(tie), sum(x[5] or 0 for x in tie)))
    print(' 未命中 卷 %6d  题 %7d' % (len(miss), sum(x[3] or 0 for x in miss)))
    kp_cnt = collections.Counter(x[4] for x in hit)
    print(' 覆盖知识点 %d 个；top10' % len(kp_cnt), kp_cnt.most_common(10))
    print(' 册未知 %d 卷、无关键词 %d 卷' % (
        sum(1 for x in miss if x[4] == '册未知'), sum(1 for x in miss if x[4] == '无关键词')))

    os.makedirs(OUT, exist_ok=True)
    p1 = os.path.join(OUT, 'kp按节_卷级映射_20261205.csv')
    with io.open(p1, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '册', '节', '知识点', '题数', '判据'])
        w.writerows(hit)
    p2 = os.path.join(OUT, 'kp按节_待核_20261205.csv')
    with io.open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '册', '首选知识点', '次选', '题数', '原因'])
        w.writerows(tie)
    p3 = os.path.join(OUT, 'kp按节_未命中_20261205.csv')
    with io.open(p3, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '册', '题数', '原因'])
        w.writerows(miss)
    print('清单:', p1)

    if sample:
        print('=== 抽样 %d 条（命中）' % sample)
        step = max(1, len(hit) // sample)
        for x in hit[::step][:sample]:
            print('  %s | %s | %s | %s | %d题' % (x[0], (x[1] or '')[:40], x[2], x[4], x[5] or 0))

    if run:
        upd = 0
        for x in hit:
            cur.execute("UPDATE questions SET kp=? WHERE resource_id=? AND coalesce(kp,'')=''", (x[4], x[0]))
            upd += cur.rowcount
        c.commit()
        print('已写库，题目 kp 回填', upd)
        print('全库带 kp 题数', cur.execute("SELECT COUNT(*) FROM questions WHERE coalesce(kp,'')<>''").fetchone()[0])


if __name__ == '__main__':
    main()
