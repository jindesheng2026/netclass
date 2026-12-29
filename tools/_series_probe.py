# -*- coding: utf-8 -*-
u"""实验：多套卷合并文件按「题号回退 + 紧凑答案块」切段，逐段解析"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

KEY = re.compile(u'(\\d{1,3})\\s*[.．、]\\s*([A-D])')


def compact_keys(lines):
    """紧凑答案行：一行里 ≥3 个「N．字母」且编号从 1 起连续"""
    out = []
    for i, ln in enumerate(lines):
        ms = KEY.findall(ln)
        if len(ms) < 3:
            continue
        nums = [int(a) for a, b in ms]
        if nums[0] != 1:
            continue
        inc = sum(1 for a, b in zip(nums, nums[1:]) if b == a + 1)
        if inc >= len(nums) - 2:
            out.append(i)
    return out


def stem_starts(lines, ans_rows):
    """题目段起点：题号回到 1、上一个题号 ≥10，且不是紧凑答案行"""
    out, prev = [], 0
    for i, ln in enumerate(lines):
        if i in ans_rows:
            continue
        m = parser.NUM_LINE.match(ln)
        if not m:
            continue
        n = int(m.group(1))
        if n == 1 and prev >= 10:
            out.append(i)
        prev = n
    return out


def run(rid, verbose=True):
    c = sqlite3.connect(r'data/app.db', timeout=60)
    c.row_factory = sqlite3.Row
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    ks = compact_keys(lines)
    ss = stem_starts(lines, set(ks))
    if verbose:
        print(u'rid=%s 行 %d | 答案块 %d 个(首个%d) | 题目段起点 %d 个' % (rid, len(lines), len(ks), ks[0] if ks else -1, len(ss)))
        print(u'  答案块位置', ks[:8], u'…', ks[-2:])
        print(u'  题目段位置', ss[:8], u'…', ss[-2:])

    # 段边界 = 题目段起点；每段末尾拼上它自己的答案块（题目段 i 到题目段 i+1 之间）
    bounds = [0] + [x for x in ss if x < (ks[0] if ks else len(lines))] + [ks[0] if ks else len(lines)]
    total_q = total_a = 0
    for k in range(len(bounds) - 1):
        seg = lines[bounds[k]:bounds[k + 1]]
        if len(seg) < 20:
            continue
        if k < len(ks):
            end = ks[k + 1] if k + 1 < len(ks) else len(lines)
            seg = seg + lines[ks[k]:end]
        qs2 = parser.parse_lines(seg, subject=(r['subject'] or ''), keep_num=True)
        if isinstance(qs2, tuple):
            qs2 = qs2[0]
        n = len(qs2)
        a = sum(1 for q in qs2 if (q.get('answer') or u'').strip())
        total_q += n
        total_a += a
        if verbose and n:
            print(u'    段%-2d 行%-5d 题%3d 有答案%3d' % (k, len(seg), n, a))
    print(u'  合计：题 %d / 有答案 %d（一次整卷解析时：题 %d / 有答案 %d）'
          % (total_q, total_a, 0, 0))
    return total_q, total_a


if __name__ == '__main__':
    for rid in [int(x) for x in sys.argv[1:]] or [14613]:
        run(rid)
