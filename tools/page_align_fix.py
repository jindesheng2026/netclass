# -*- coding: utf-8 -*-
r"""page_align_fix.py —— 按页对照修复器（v2：只替换、不插入）
库内题干当骨架，到 PDF 同页取原文，字符级对齐，只补坏位置，不动整句，不串前后文。
用法:
  python page_align_fix.py <卷id> --dry
  python page_align_fix.py <卷id> --apply
"""
import sys, os, re, difflib, csv
sys.stderr = open('nul', 'w')
import fitz, sqlite3

DB = r'E:\jin\netclass\data\app.db'
FF = chr(0xFFFD)
NOISE = re.compile(r'第\s*\d+\s*页\s*共\s*\d+\s*页|微信公众号[：:].*|（学生版）|\(学生版\)')
CN = re.compile(r'[\u4e00-\u9fa5]')

def norm(s):
    return re.sub(r'\s+', '', NOISE.sub('', s or ''))

def anchor(s):
    """定位锚：只留中文和数字，因为 PDF 侧的字母是 FFFD"""
    return ''.join(ch for ch in norm(s) if CN.match(ch) or ch.isdigit())

def is_bad(seg):
    if not seg: return False
    if FF in seg: return True
    if '°' in seg: return True
    if len(seg) <= 1 and not seg.isalnum(): return True
    return False

def good(seg):
    if not seg: return False
    if FF in seg: return False
    return bool(CN.search(seg)) or '°' in seg

def align_fix(stem, page):
    a = norm(stem); b = norm(page)
    if not a or not b: return None, 0
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    m = sm.find_longest_match(0, len(a), 0, len(b))
    if m.size < 8: return None, 0
    out = []; changed = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        seg_a = a[i1:i2]; seg_b = b[j1:j2]
        if tag == 'equal':
            out.append(seg_a); continue
        if tag == 'insert':
            # 只补 °，且必须紧跟数字、下一字符必须是中文/标点/结尾
            if seg_b == '°':
                prev = out[-1][-1] if (out and out[-1]) else ''
                nxt = a[i2] if i2 < len(a) else ''
                if prev.isdigit() and (not nxt or CN.match(nxt) or nxt in '，,。．；;）)】、'):
                    out.append('°'); changed += 1
            continue
        if tag == 'delete':
            # 只删孤立的 °
            if seg_a == '°':
                changed += 1
            else:
                out.append(seg_a)
            continue
        # replace
        if is_bad(seg_a) and good(seg_b):
            out.append(seg_b); changed += 1
        elif is_bad(seg_a) and not seg_b:
            out.append(seg_a)
        else:
            out.append(seg_a)
    return ''.join(out), changed

def main():
    rid = int(sys.argv[1])
    apply = '--apply' in sys.argv
    c = sqlite3.connect(DB, timeout=180); c.text_factory = str; cur = c.cursor()
    path = cur.execute("select path,name from resources where id=?", (rid,)).fetchone()
    d = fitz.open(path[0])
    pages = [norm(d[i].get_text('text')) for i in range(d.page_count)]
    d.close()
    pages_a = [anchor(p) for p in pages]
    def amap(p):
        return [i for i, ch in enumerate(p) if CN.match(ch) or ch.isdigit()]
    maps = [amap(p) for p in pages]
    qs = cur.execute("select id,seq,stem,options,answer,analysis,pickable from questions where resource_id=? order by seq", (rid,)).fetchall()
    print('卷 %s %s | %d 题 | %d 页' % (rid, path[1][:34], len(qs), len(pages)))
    rows = []
    for qid, seq, s, o, a, an, pk in qs:
        if not s: continue
        a_n = norm(s)
        key = anchor(s)[:24]
        best = None; bsz = 0
        for i, pa in enumerate(pages_a):
            sm = difflib.SequenceMatcher(None, key, pa, autojunk=False)
            r = sm.find_longest_match(0, len(key), 0, len(pa))
            if r.size > bsz: bsz = r.size
            if r.size >= 10 and (best is None or r.size > best[0]):
                best = (r.size, i, r.b)
        if best is None:
            rows.append((qid, seq, s, s, 0, '未定位'))
            print('  [miss] #%s key=%s … 最佳size=%d' % (qid, key[:14], bsz)); continue
        am = maps[best[1]]
        ba = best[2]
        if not am or ba >= len(am):
            rows.append((qid, seq, s, s, 0, '映射失败')); continue
        raw_st = max(0, am[ba] - 6)
        ai_end = min(len(am) - 1, ba + len(a_n) + 20)
        win = pages[best[1]][raw_st: am[ai_end] + 10]
        ns, ch = align_fix(s, win)
        if ns is None:
            rows.append((qid, seq, s, s, 0, '页%d 锚不足' % (best[1] + 1))); continue
        # 后处理：数字夹 ° 一定是乱插（4°5 → 45）
        ns2 = re.sub(r'(\d)°(?=\d)', r'\1', ns)
        if ns2 != ns: ch += 1; ns = ns2
        # 污染回退：串入下一题/题型标题/页眉
        if re.search(r'题型[一二三四五六七八九十]|能力提升练|基础过关练|微信公众号|第\d+页共', ns) \
           or re.search(r'(?<![\d.])\d+．', ns) or ns.count('【IMG') > s.count('【IMG'):
            rows.append((qid, seq, s, s, 0, '页%d 污染回退' % (best[1] + 1))); continue
        rows.append((qid, seq, s, ns, ch, '页%d' % (best[1] + 1)))
    for qid, seq, old, new, ch, note in rows:
        if ch:
            print('#%s seq%s [改%d处 %s]' % (qid, seq, ch, note))
            print('   前:', re.sub(r'\s+', ' ', old)[:130])
            print('   后:', re.sub(r'\s+', ' ', new)[:130])
    nchg = sum(1 for r in rows if r[4])
    from collections import Counter
    print(Counter(r[5] for r in rows))
    print('-' * 70)
    print('共 %d 题，改动 %d 题，未定位 %d 题' % (len(rows), nchg, sum(1 for r in rows if '未定位' in r[5] or '锚不足' in r[5])))
    if apply:
        for qid, seq, old, new, ch, note in rows:
            if ch: cur.execute("update questions set stem=? where id=?", (new, qid))
        c.commit(); print('[apply] 已写库')
    else:
        outp = os.path.join(os.path.dirname(DB), 'export', '%d_对照修复_dry.csv' % rid)
        with open(outp, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f); w.writerow(['题id', 'seq', '定位', '改数', '原题干', '新题干'])
            for qid, seq, old, new, ch, note in rows:
                w.writerow([qid, seq, note, ch, old, new if ch else ''])
        print('[dry] 未写库；对照已存', outp)

if __name__ == '__main__':
    main()
