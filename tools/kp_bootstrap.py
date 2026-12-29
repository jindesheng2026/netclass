# -*- coding: utf-8 -*-
"""按“节”挂 kp 的自举扩词器（干跑优先）

思路：kp_seed.json 每节只有 4 个词，8,659 卷一个词都不命中，是瓶颈。
用已确认的 2,133 卷（kp按节_卷级映射 CSV）做题频语料，给每节自动扩到 12–20 个词：
  候选 = 卷名+unit 里的 2–4 字中文 n-gram
  保留 = 该 n-gram 覆盖本节 ≥2 卷，且「本节卷数 / 全库同名卷数」≥ 0.35（有区分度）
然后拿扩词后的词表重跑打分，看命中率与抽验准确率。

用法：
  python tools\kp_bootstrap.py            # 干跑，只打印与写扩词表
  python tools\kp_bootstrap.py --sample 25
"""
import io, json, os, re, sqlite3, csv, collections, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE, 'data', 'app.db')
SEED = os.path.join(BASE, 'data', 'kp_seed.json')
EXT = os.path.join(BASE, 'data', 'kp_seed_ext.json')
CONF = os.path.join(BASE, 'data', 'export', 'kp按节_卷级映射_20261205.csv')
OUT = os.path.join(BASE, 'data', 'export')

VOLS = {'七年级': ('七上', '七下'), '八年级': ('八上', '八下'), '九年级': ('九上', '九下')}
SEC_RE = re.compile(r'(?<![\d.])(\d{1,2})[.．](\d{1,2})(?![\d.])')
CJK = re.compile(r'[\u4e00-\u9fff]+')
STOP = {'练习', '专题', '训练', '复习', '测试', '检测', '试卷', '答案', '解析', '提高', '基础',
        '提升', '期中', '期末', '月考', '单元', '第一', '第二', '第三', '分析', '学生', '教师',
        '数学', '年级', '上册', '下册', '学期', '版本', '不分', '全国', '中考', '真题', '模拟',
        '综合', '重点', '难点', '题型', '精讲', '精练', '分层', '新编', '新版'}


def load_seed():
    rows = json.load(io.open(SEED, encoding='utf-8'))
    by_vol = collections.defaultdict(list)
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


def grams(text, lo=2, hi=4):
    out = set()
    for seg in CJK.findall(text or ''):
        for n in range(lo, hi + 1):
            for i in range(len(seg) - n + 1):
                w = seg[i:i + n]
                if w not in STOP:
                    out.add(w)
    return out


def main():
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
    meta = {}
    for rid, name, unit, grade, term, qn in cur.execute(
            "SELECT id,name,unit,grade,book_term,question_count FROM resources "
            "WHERE subject='数学' AND coalesce(question_count,0)>0"):
        meta[rid] = (name or '', unit or '', grade or '', term or '', qn or 0)

    # 1) 已确认映射作语料：vol + kp -> 卷文本
    conf = []
    if os.path.exists(CONF):
        for r in csv.DictReader(io.open(CONF, encoding='utf-8-sig')):
            rid = int(r['卷id'])
            if rid in meta:
                conf.append((rid, r['册'], r['知识点']))
    print('已确认语料卷', len(conf))

    # 2) n-gram 统计：gram -> {kp: 卷数}, gram -> 全库卷数
    gram_kp = collections.defaultdict(collections.Counter)
    gram_all = collections.Counter()
    for rid, name, unit, grade, term, qn in meta.values() and []:
        pass
    for rid, (name, unit, grade, term, qn) in meta.items():
        for g in grams(name + ' ' + unit):
            gram_all[g] += 1
    for rid, vol, kp in conf:
        name, unit, _, _, _ = meta[rid]
        key = vol + '|' + kp
        for g in grams(name + ' ' + unit):
            gram_kp[g][key] += 1

    # 3) 每节补词
    ext = {}
    base_words = set()
    for vol, rows in by_vol.items():
        for sec, kp, kws in rows:
            key = vol + '|' + kp
            ext[key] = []
            for k in kws:
                for p in re.split(r'[+＋]', k):
                    base_words.add(p)
    for key in ext:
        cands = []
        for g, cnt in gram_kp.items():
            n = cnt.get(key, 0)
            if n < 2:
                continue
            share = n / float(gram_all.get(g, 1))
            if share < 0.35:
                continue
            if g in base_words or len(g) < 2:
                continue
            cands.append((n * share, n, g))
        cands.sort(reverse=True)
        ext[key] = [g for _, _, g in cands[:12]]
    tot = sum(len(v) for v in ext.values())
    print('扩词：%d 节，补 %d 词（平均 %.1f）' % (len(ext), tot, tot / max(1, len(ext))))

    # 4) 用「原词 + 扩词」重跑打分
    def kw_hit(kw, text):
        parts = [p for p in re.split(r'[+＋]', kw) if p]
        return bool(parts) and all(p in text for p in parts)

    def score(text, cands, sec_hint=None):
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
                    out[i] = (v + 2, k, s)
        out.sort(reverse=True)
        return out

    hit, tie, miss = [], [], []
    for rid, (name, unit, grade, term, qn) in meta.items():
        text = name + ' ' + unit
        vol = vol_of(grade, term, name)
        if not vol:
            miss.append((rid, name, '', qn, '册未知'))
            continue
        cands = [(sec, kp, [k for k in kws] + ext.get(vol + '|' + kp, []))
                 for sec, kp, kws in by_vol.get(vol, [])]
        sec_hint = None
        m = SEC_RE.search(text)
        if m:
            sec_hint = m.group(1) + '.' + m.group(2)
        sc = score(text, cands, sec_hint)
        if not sc:
            miss.append((rid, name, vol, qn, '无关键词'))
            continue
        if len(sc) > 1 and sc[0][0] - sc[1][0] < 1:
            tie.append((rid, name, vol, sc[0][1], sc[1][1], qn, '不领先'))
            continue
        hit.append((rid, name, vol, sc[0][2], sc[0][1], qn, 'kw%d' % sc[0][0]))

    print('=== 扩词后')
    print(' 命中  卷 %6d  题 %7d' % (len(hit), sum(x[5] or 0 for x in hit)))
    print(' 待核  卷 %6d  题 %7d' % (len(tie), sum(x[5] or 0 for x in tie)))
    print(' 未命中 卷 %6d  题 %7d' % (len(miss), sum(x[3] or 0 for x in miss)))
    print(' 覆盖知识点 %d' % len({x[4] for x in hit}))

    json.dump(ext, io.open(EXT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    p = os.path.join(OUT, 'kp按节_扩词版映射_20261205.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '册', '节', '知识点', '题数', '判据'])
        w.writerows(hit)
    print('扩词表', EXT, '| 映射', p)
    if sample:
        print('=== 抽样 %d（扩词版命中）' % sample)
        step = max(1, len(hit) // sample)
        for x in hit[::step][:sample]:
            print('  %s | %s | %s | %s | %d题' % (x[0], (x[1] or '')[:44], x[2], x[4], x[5] or 0))


if __name__ == '__main__':
    main()
