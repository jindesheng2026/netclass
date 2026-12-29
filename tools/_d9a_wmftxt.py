import sys, struct, os, re, sqlite3, collections
sys.stdout.reconfigure(encoding='utf-8')

def records(path):
    b = open(path, 'rb').read()
    off = 22 if b[:4] == b'\xd7\xcd\xc6\x9a' else 0
    off += 18
    out = []
    while off + 6 <= len(b):
        size, func = struct.unpack_from('<IH', b, off)
        if size < 3: break
        out.append((func, b[off + 6: off + size * 2]))
        off += size * 2
        if func == 0: break
    return out

def wmf_text(path):
    items = []
    for func, pr in records(path):
        if func == 0x0A32 and len(pr) >= 8:
            y, x, cnt, opt = struct.unpack_from('<hhHH', pr, 0)
            off = 8
            if opt & 0x0006:
                off += 8
            s = pr[off:off + cnt]
            items.append((y, x, s))
    return items

def linearize(items):
    if not items: return ''
    rows = collections.defaultdict(list)
    for y, x, s in items:
        rows[y].append((x, s))
    order = sorted(rows, key=lambda k: -k)   # y 大在下？先按 y 从上到下
    lines = []
    for y in order:
        seg = ''.join(s.decode('latin-1', 'ignore') for _, s in sorted(rows[y]))
        lines.append((y, seg))
    return lines

c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
IMG = re.compile(r'【IMG:([^】]+)】')
stem = c.execute('SELECT stem FROM questions WHERE id=13577').fetchone()['stem']
fs = IMG.findall(stem)
md = r'E:\jin\netclass\data\media\31777'
ok = empty = 0
out = []
for i, f in enumerate(fs, 1):
    w = os.path.join(md, os.path.splitext(f)[0] + '.wmf')
    if not os.path.exists(w):
        if f.lower().endswith('.png'):
            w2 = os.path.join(md, f)
            # 没有 wmf 的 png 是转换产物，跳过
        out.append((i, f, '（无 wmf）'))
        empty += 1
        continue
    items = wmf_text(w)
    if not items:
        out.append((i, f, '（无文字=图形）'))
        empty += 1
        continue
    lines = linearize(items)
    txt = ' / '.join(s for _, s in lines if s.strip())
    out.append((i, f, txt))
    ok += 1
print('99 张里：有文字 %d 张，无文字（真图形）%d 张' % (ok, empty))
print('--- 逐张（前 40）---')
for i, f, t in out[:40]:
    print('%3d %-22s %s' % (i, f, t))
print('--- 提取到的字符集 ---')
chars = collections.Counter()
for i, f, t in out:
    for ch in t: chars[ch] += 1
print(sorted(chars.items(), key=lambda x: -x[1])[:60])
