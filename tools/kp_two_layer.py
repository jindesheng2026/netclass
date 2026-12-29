# -*- coding: utf-8 -*-
r"""kp_two_layer.py —— 按“章级 + 节级”两层写 kp
格式：第X章 章名 > X.Y 知识点
数据源：kp按节_卷级映射_20261205.csv（命中）+ kp按节_待核_20261205.csv（取首选）
用法:
  python kp_two_layer.py            # 干跑
  python kp_two_layer.py --run      # 写库
  python kp_two_layer.py --sample 20
"""
import io, os, re, csv, json, sqlite3, collections, sys

BASE = r'E:\jin\netclass'
DB = os.path.join(BASE, 'data', 'app.db')
EXP = os.path.join(BASE, 'data', 'export')
SEED = os.path.join(BASE, 'data', 'kp_seed.json')


def load_seed():
    rows = json.load(io.open(SEED, encoding='utf-8'))
    by_sec, by_kp = collections.defaultdict(list), {}
    for r in rows:
        ch = '第%s章 %s' % (r['chapter'], r['chapter_name'])
        by_sec[(r['vol'], r['section'])].append((ch, r['kp']))
        by_kp.setdefault((r['vol'], r['kp']), (ch, r['kp']))
        if r.get('section_name') and r['section_name'] != r['kp']:
            by_kp.setdefault((r['vol'], r['section_name']), (ch, r['kp']))
    return by_sec, by_kp


def related(kp, name):
    """节号命中的知识点与卷名有没有字面关联；用来拦跨版本/误标 edition 的错挂"""
    if not name or not kp:
        return True
    grams = [kp[i:i + 2] for i in range(len(kp) - 1)]
    return any(g in name for g in grams)


def pick_in_sec(cands, name):
    """一节多个知识点：按与卷名的 2-gram 重叠数取最高，平局取第一个"""
    if not name:
        return cands[0]
    best, bs = cands[0], -1
    for ch, k in cands:
        s = sum(1 for i in range(len(k) - 1) if k[i:i + 2] in name)
        if s > bs:
            bs, best = s, (ch, k)
    return best


def load_edition():
    c = sqlite3.connect(DB, timeout=120); c.text_factory = str
    d = {str(r[0]): (r[1] or '') for r in c.execute("select id,edition from resources")}
    c.close()
    return d


SEC_RE = re.compile(r'(?<![\d.])(\d{1,2})[.．](\d{1,2})(?![\d.])')
# 整卷级考卷：只挂章，不挂单节（否则一次函数整卷会被挂成“正比例函数”）
CHAP_ONLY = re.compile(r'单元|综合测试|章末|基础测试|基础卷|提升卷|拔尖卷|期末|月考|期中|知识清单|考点清单|总复习|学业水平|阶段测试|质量监测')

def sec_from_name(name):
    m = SEC_RE.search(name or '')
    return (m.group(1) + '.' + m.group(2)) if m else None


def main():
    run = '--run' in sys.argv
    sample = 20
    if '--sample' in sys.argv:
        try: sample = int(sys.argv[sys.argv.index('--sample') + 1])
        except Exception: pass
    by_sec, by_kp = load_seed()
    ed = load_edition()

    m = {}   # rid -> (kp2, 来源)
    # 1) 卷级映射
    p1 = os.path.join(EXP, 'kp按节_卷级映射_20261205.csv')
    rows1 = list(csv.reader(io.open(p1, encoding='utf-8-sig')))[1:]
    by_sec_hit = by_kp_hit = both_miss = chap_cnt = 0
    for rid, name, vol, sec, kp, qn, why in rows1:
        is_renjiao = '人教' in (ed.get(rid) or '')
        # 人教版 2024 新教材节号重排过，旧 seed 对不上，禁用节号
        if re.search(r'2024|新教材', name or ''):
            is_renjiao = False
        # 整章考卷 / 卷名只写“第N章”无节号：只挂章级
        chap_like = CHAP_ONLY.search(name or '') or (
            re.search(r'第\s*\d+\s*章', name or '') and not sec_from_name(name))
        if chap_like:
            ch = None
            if is_renjiao and (vol, sec) in by_sec:
                ch = by_sec[(vol, sec)][0][0]
            elif (vol, kp) in by_kp:
                ch = by_kp[(vol, kp)][0]
            if ch:
                m[rid] = (ch, 'chap'); chap_cnt += 1
                continue
        # 人教卷：卷名自带节号优先，其次清单节号；非人教：只用知识点名
        sn = sec_from_name(name) if is_renjiao else None
        if sn and (vol, sn) in by_sec:
            ch, k = pick_in_sec(by_sec[(vol, sn)], name)
            if related(k, name):
                m[rid] = ('%s > %s' % (ch, k), 'sec名')
                by_sec_hit += 1
                continue
        if is_renjiao and (vol, sec) in by_sec:
            ch, k = pick_in_sec(by_sec[(vol, sec)], name)
            if related(k, name):
                m[rid] = ('%s > %s' % (ch, k), 'sec')
                by_sec_hit += 1
                continue
        if (vol, kp) in by_kp:
            ch, k = by_kp[(vol, kp)]
            if related(k, name):
                m[rid] = ('%s > %s' % (ch, k), 'kp')
                by_kp_hit += 1
            else:
                both_miss += 1
        else:
            both_miss += 1

    # 2) 待核（取首选）
    p2 = os.path.join(EXP, 'kp按节_待核_20261205.csv')
    rows2 = list(csv.reader(io.open(p2, encoding='utf-8-sig')))[1:]
    tie_hit = 0
    for rid, name, vol, first, second, qn, why in rows2:
        if rid in m: continue
        if (vol, first) in by_kp:
            ch, k = by_kp[(vol, first)]
            m[rid] = ('%s > %s' % (ch, k), 'tie')
            tie_hit += 1

    print('=== 两层映射结果')
    print('  卷级映射 %d 卷：整章只挂章 %d、按节命中 %d、按知识点兜底 %d、定不了章 %d' % (len(rows1), chap_cnt, by_sec_hit, by_kp_hit, both_miss))
    print('  待核 %d 卷：补入 %d' % (len(rows2), tie_hit))
    print('  合计可挂 %d 卷' % len(m))

    # 章节覆盖
    chs = collections.Counter(v[0].split(' > ')[0] for v in m.values())
    print('  覆盖章 %d 个；top8' % len(chs), chs.most_common(8))

    print('=== 样例 %d 条' % sample)
    step = max(1, len(m) // sample)
    for i, (rid, (kp2, src)) in enumerate(list(m.items())[::step][:sample]):
        nm = next((r[1] for r in rows1 if r[0] == rid), '')
        print('  卷%-6s %-38s %s' % (rid, nm[:36], kp2))

    if run:
        c = sqlite3.connect(DB, timeout=180); c.text_factory = str
        cur = c.cursor(); upd = 0
        for rid, (kp2, src) in m.items():
            cur.execute("UPDATE questions SET kp=? WHERE resource_id=? AND coalesce(kp,'')=''", (kp2, int(rid)))
            upd += cur.rowcount
        c.commit()
        print('已写库：题目 kp 回填 %d 条' % upd)
        print('全库带 kp 题数', cur.execute("SELECT COUNT(*) FROM questions WHERE coalesce(kp,'')<>''").fetchone()[0])
        c.close()
    else:
        print('[dry] 未写库')


if __name__ == '__main__':
    main()
