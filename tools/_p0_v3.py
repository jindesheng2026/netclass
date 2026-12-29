# -*- coding: utf-8 -*-
u"""v3：只改答案区起点（紧凑答案行优先），全卷一次解析，看答案能抽多少"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

KEY = re.compile(u'(\\d{1,3})\\s*[.．、]\\s*([A-D])')
_orig = parser.detect_answer_start


def compact_keys(lines):
    out = []
    for i, ln in enumerate(lines):
        ms = KEY.findall(ln)
        if len(ms) < 3:
            continue
        nums = [int(a) for a, b in ms]
        if nums[0] != 1:
            continue
        if sum(1 for a, b in zip(nums, nums[1:]) if b == a + 1) >= len(nums) - 2:
            out.append(i)
    return out


def patched(lines):
    ks = compact_keys(lines)
    o = _orig(lines)
    if ks and (o is None or ks[0] < o):
        return ks[0]
    return o


parser.detect_answer_start = patched

for rid in [int(x) for x in sys.argv[1:]] or [14613]:
    c = sqlite3.connect(r'data/app.db', timeout=60)
    c.row_factory = sqlite3.Row
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    ks = compact_keys(lines)
    qs = parser.parse_lines(lines, subject=(r['subject'] or ''), keep_num=True)
    if isinstance(qs, tuple):
        qs = qs[0]
    a = sum(1 for q in qs if (q.get('answer') or u'').strip())
    print(u'rid=%s 行%d 原detect=%s 新detect=%s | 题%d 有答案%d' % (
        rid, len(lines), _orig(lines), ks[0] if ks else None, len(qs), a))
    for q in qs[:6]:
        print(u'   seq%s [%s] ans=%r stem=%s' % (q.get('seq'), q.get('qtype'), (q.get('answer') or '')[:24], (q.get('stem') or '')[:40]))
