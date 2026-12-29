# -*- coding: utf-8 -*-
"""版面级公式还原：把 PDF 里用坐标排版的分数、上标按位置还原成线性文本。

PDF 的文字层是按字体画出来的，分数在文字层里只是「分子一行、分母一行」，
x 坐标才对得上；不还原就会得到 "(- )2" 这种缺分母的残式。

用法（自测单页）：
    python tools/formula_layout.py <卷ID> <页码> [起始行 行数]
"""
import re
import sys

SUP = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
       '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', 'n': 'ⁿ'}

# 这份卷的运算符用 Symbol 字体私用区码位画，直接抽出来是 \uf02d 这类乱码
PUA = {0xF02D: '-', 0xF02B: '+', 0xF0B4: '×', 0xF0B8: '÷', 0xF03D: '=',
       0xF03C: '<', 0xF03E: '>', 0xF0B1: '±', 0xF0A3: '≤', 0xF0B3: '≥',
       0xF0B9: '≠', 0xF0BB: '≈', 0xF0D6: '√', 0xF0B0: '°', 0xF0E6: '（',
       0xF0E7: '）', 0xF0E8: '（', 0xF0F6: '）', 0xF070: 'π'}


def _fix(s):
    return ''.join(PUA.get(ord(ch), ch) for ch in s)


def _frac_bars(page):
    """分数线：极细的横线（line 或 细长 rect），这份卷宽度只有 6-13pt"""
    out = []
    for src in (page.lines, page.rects):
        for l in src:
            w = abs(l['x1'] - l['x0'])
            h = abs(l['bottom'] - l['top'])
            if h <= 1.2 and 5 <= w <= 80:
                out.append({'x0': min(l['x0'], l['x1']), 'x1': max(l['x0'], l['x1']),
                            'top': min(l['top'], l['bottom']), 'bottom': max(l['top'], l['bottom'])})
    return out


def _chars(page):
    return [{'t': _fix(c['text']), 'x0': c['x0'], 'x1': c['x1'], 'top': c['top'],
             'bottom': c['bottom'], 'size': c['size'], 'kind': 'c'} for c in page.chars]


def _join(ts):
    return ''.join(x['t'] for x in sorted(ts, key=lambda z: z['x0']))


def _wrap(s):
    """分子分母里带运算符/乘除时加括号，避免 a+b/c 歧义"""
    s = s.strip()
    if not s:
        return s
    if re.fullmatch(r'[\w\u00b2\u00b3\u2074-\u2079.]+', s):
        return s
    return '(%s)' % s


def build_tokens(page, up=26):
    """返回该页的排版 token（字符 + 合成后的分数）"""
    chars = _chars(page)
    tok_id = {i: True for i in range(len(chars))}
    tokens = list(chars)
    for bar in sorted(_frac_bars(page), key=lambda z: -z['top']):
        cx = lambda c: (c['x0'] + c['x1']) / 2
        num = [i for i, c in enumerate(chars) if tok_id.get(i)
               and c['bottom'] <= bar['top'] + 1.5 and c['top'] >= bar['top'] - up
               and bar['x0'] - 3 <= cx(c) <= bar['x1'] + 3]
        den = [i for i, c in enumerate(chars) if tok_id.get(i)
               and c['top'] >= bar['bottom'] - 1.5 and c['bottom'] <= bar['bottom'] + up
               and bar['x0'] - 3 <= cx(c) <= bar['x1'] + 3]
        if not num or not den:
            continue
        # 分子/分母内部再按行拼（分子多行说明识别错了，跳过）
        if len(set(round(chars[i]['top'], 1) for i in num)) > 2:
            continue
        if len(set(round(chars[i]['top'], 1) for i in den)) > 2:
            continue
        ntxt = _wrap(_join([chars[i] for i in num]))
        dtxt = _wrap(_join([chars[i] for i in den]))
        # 带分数：分数线左侧紧贴的整数（如 3 8/9），不认出来会被拼成 38/9
        k_idx = [i for i, c in enumerate(chars) if tok_id.get(i) and c['t'].isdigit()
                 and bar['x0'] - 6 <= c['x1'] <= bar['x0'] + 1
                 and abs((c['top'] + c['bottom']) / 2 - bar['top']) < 6]
        ktxt = _join([chars[i] for i in k_idx])
        size = max(max(chars[i]['size'] for i in num), max(chars[i]['size'] for i in den))
        tok = {'t': ('%s %s/%s' % (ktxt, ntxt, dtxt)) if ktxt else ('%s/%s' % (ntxt, dtxt)),
               'x0': min([bar['x0']] + [chars[i]['x0'] for i in k_idx]),
               'x1': bar['x1'],
               'top': min(chars[i]['top'] for i in num),
               'bottom': max(chars[i]['bottom'] for i in den),
               'size': size, 'kind': 'frac'}
        for i in num + den + k_idx:
            tok_id[i] = False
        tokens.append(tok)
    return [t for i, t in enumerate(tokens) if t['kind'] != 'c' or tok_id.get(i, True)]


def layout_lines(page, up=26):
    """还原成文本行列表"""
    toks = build_tokens(page, up)
    toks.sort(key=lambda z: (z['top'] + z['bottom']) / 2)
    lines = []
    for t in toks:
        yc = (t['top'] + t['bottom']) / 2
        if lines and abs(yc - lines[-1]['yc']) <= max(t['size'], lines[-1]['size']) * 0.62:
            lines[-1]['ts'].append(t)
            n = len(lines[-1]['ts'])
            lines[-1]['yc'] = (lines[-1]['yc'] * (n - 1) + yc) / n
            lines[-1]['size'] = max(lines[-1]['size'], t['size'])
        else:
            lines.append({'ts': [t], 'yc': yc, 'size': t['size']})

    out = []
    for ln in lines:
        base = sorted(ln['ts'], key=lambda z: -z['size'])[len(ln['ts']) // 2]['size']
        base_bottom = max([z['bottom'] for z in ln['ts'] if z['size'] >= base * 0.9] or [ln['yc']])
        buf = []
        prev = None
        x_head = min(z['x0'] for z in ln['ts'])
        for t in sorted(ln['ts'], key=lambda z: z['x0']):
            small = t['size'] < base * 0.82
            high = t['bottom'] < base_bottom - base * 0.12
            tight = prev is not None and (t['x0'] - prev['x1']) < base * 0.8
            # 行首 14pt 内的数字是题号（「308、」字号比正文小），一律不当上标
            head_num = t['t'].isdigit() and (t['x0'] - x_head) < 14
            if small and high and tight and not head_num and re.fullmatch(r'[\d\w+\-]{1,4}', t['t']):
                s = ''.join(SUP.get(ch, ch) for ch in t['t'])
                if all(ch in SUP for ch in t['t']):
                    buf.append(s)
                else:
                    buf.append('^(%s)' % t['t'])
            else:
                buf.append(t['t'])
            prev = t
        out.append(''.join(buf).strip())
    return [x for x in out if x]


if __name__ == '__main__':
    import sqlite3
    import pdfplumber
    sys.path.insert(0, '.')
    rid = int(sys.argv[1])
    pno = int(sys.argv[2]) - 1
    start = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    c = sqlite3.connect('data/app.db')
    path = c.execute('select path from resources where id=?', (rid,)).fetchone()[0]
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[pno]
        rows = layout_lines(page)
    print('#%d 第%d页 还原 %d 行' % (rid, pno + 1, len(rows)))
    for i, r in enumerate(rows[start - 1:start - 1 + n], start):
        print('%4d | %s' % (i, r))
