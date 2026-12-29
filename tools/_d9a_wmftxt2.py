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

def wmf_items(path):
    """返回 [(abs_y, abs_x, text)]，用 MOVETO 修正 ExtTextOut 的相对坐标"""
    cur = (0, 0)
    items = []
    for func, pr in records(path):
        if func == 0x0214 and len(pr) >= 4:            # META_MOVETO
            cur = struct.unpack_from('<hh', pr, 0)
        elif func == 0x0A32 and len(pr) >= 8:          # META_EXTTEXTOUT
            y, x, cnt, opt = struct.unpack_from('<hhHH', pr, 0)
            off = 8
            if opt & 0x0006: off += 8
            s = pr[off:off + cnt].decode('latin-1', 'ignore')
            ay, ax = (y, x) if (y or x) else cur
            if s: items.append((ay, ax, s))
    return items

def render(items):
    """按 y 分行（y 相近合并），行内按 x 拼接；y 差大视为上下结构，用 / 表示"""
    if not items: return ''
    ys = sorted(set(y for y, _, _ in items))
    # 聚类 y
    groups, cur = [], [ys[0]]
    for y in ys[1:]:
        if abs(y - cur[-1]) <= 30: cur.append(y)
        else: groups.append(cur); cur = [y]
    groups.append(cur)
    lines = []
    for g in groups:
        seg = ''.join(s for y, x, s in sorted([it for it in items if it[0] in g], key=lambda t: t[1]))
        lines.append(seg)
    return ' / '.join(lines)

c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
IMG = re.compile(r'【IMG:([^】]+)】')
stem = c.execute('SELECT stem FROM questions WHERE id=13577').fetchone()['stem']
fs = IMG.findall(stem)
md = r'E:\jin\netclass\data\media\31777'
for i in (1, 2, 6, 7, 9, 10, 18, 19, 46, 54, 60, 72, 99):
    if i > len(fs): continue
    f = fs[i - 1]
    w = os.path.join(md, os.path.splitext(f)[0] + '.wmf')
    print('%3d %-20s wmf=%s' % (i, f, os.path.exists(w)))
    if os.path.exists(w):
        print('      -> %r' % render(wmf_items(w)))
