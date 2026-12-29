# -*- coding: utf-8 -*-
"""源卷坐标层文本还原（D673 基类）。

PDF 文字层把公式按字体/位置拆成多个 block，入库解析器按 block 顺序拼接，
就会得到「∴ = ，」加一堆散落的分子分母，也就是 R18 formula_blank。
本模块改按 (y, x) 坐标重排 span，并用分数线（vector 细横线）把上下两行
字符合成 (A)/(B)，得到与视觉一致的坐标层文本行。

只做还原，不改库；供 tools/vol_rebuild.py 调用。
"""
import re

# Symbol/MathType 字体私用区与错映射符号
PUA = {
    0xF05C: '∴', 0xF05C + 0x10000: '∴',
    0xF03D: '=', 0xF02D: '-', 0xF02B: '+', 0xF0B4: '×', 0xF0B8: '÷',
    0xF03C: '<', 0xF03E: '>', 0xF0B1: '±', 0xF0A3: '≤', 0xF0B3: '≥',
    0xF0B9: '≠', 0xF0BB: '≈', 0xF0D6: '√', 0xF0B0: '°', 0xF070: 'π',
    0xF061: 'a', 0xF062: 'b', 0xF063: 'c', 0xF064: 'd', 0xF065: 'e',
    0xF066: 'f', 0xF067: 'g', 0xF068: 'h', 0xF069: 'i', 0xF06A: 'j',
    0xF06B: 'k', 0xF06C: 'l', 0xF06D: 'm', 0xF06E: 'n', 0xF06F: 'o',
    0xF070 + 0x10000: 'p', 0xF071: 'p', 0xF072: 'q', 0xF073: 'r',
    0xF074: 's', 0xF075: 't', 0xF076: 'u', 0xF077: 'v', 0xF078: 'w',
    0xF079: 'x', 0xF07A: 'y', 0xF07B: 'z',
    0xF041: 'A', 0xF042: 'B', 0xF043: 'C', 0xF044: 'D', 0xF045: 'E',
    0xF046: 'F', 0xF047: 'G', 0xF048: 'H', 0xF049: 'I', 0xF04A: 'J',
    0xF04B: 'K', 0xF04C: 'L', 0xF04D: 'M', 0xF04E: 'N', 0xF04F: 'O',
    0xF050: 'P', 0xF051: 'Q', 0xF052: 'R', 0xF053: 'S', 0xF054: 'T',
    0xF055: 'U', 0xF056: 'V', 0xF057: 'W', 0xF058: 'X', 0xF059: 'Y',
    0xF05A: 'Z',
}
SUP = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
       '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', 'n': 'ⁿ'}


def fix_text(s):
    """字符归一：PUA/代理对数学字母 → 可读字符。"""
    out = []
    for ch in s:
        o = ord(ch)
        if 0xE000 <= o <= 0xF8FF:
            out.append(PUA.get(o, ch))
        elif 0xD800 <= o <= 0xDBFF:
            # 孤立高代理：源卷子集化字体丢字母，只能标记占位，绝不猜
            out.append(' ')
        elif 0xDC00 <= o <= 0xDFFF:
            out.append(' ')
        elif 0x1D400 <= o <= 0x1D7FF:
            b = (o - 0x1D400) % 52
            out.append(chr(65 + b) if b < 26 else chr(97 + b - 26))
        else:
            out.append(ch)
    return ''.join(out).replace('−', '-').replace('＝', '=').replace('，', '，')


def _sym_font(font):
    f = (font or '').lower()
    return ('symbol' in f or 'mt extra' in f or 'math' in f)


def char_tokens(page):
    """字符级 token，带 bbox / size / 字体。"""
    raw = page.get_text('rawdict')
    toks = []
    for b in raw.get('blocks', []):
        for ln in b.get('lines', []):
            for sp in ln.get('spans', []):
                font = sp.get('font', '')
                for ch in sp.get('chars', []):
                    t = fix_text(ch['c'])
                    if not t.strip():
                        continue
                    bb = ch['bbox']
                    toks.append({
                        't': t, 'x0': bb[0], 'x1': bb[2],
                        'y0': bb[1], 'y1': bb[3],
                        'size': sp.get('size', 10.0), 'font': font,
                        'sym': _sym_font(font),
                    })
    return toks


def frac_bars(page):
    """分数线：极细的水平 vector 线或细长 rect。"""
    out = []
    for g in page.get_drawings():
        for it in g.get('items', []):
            if it[0] == 'l':
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 1.0 and 5 <= abs(a.x - b.x) <= 140:
                    out.append((min(a.x, b.x), max(a.x, b.x), (a.y + b.y) / 2))
            elif it[0] == 're':
                r = it[1]
                if r.height <= 1.2 and 5 <= r.width <= 140:
                    out.append((r.x0, r.x1, (r.y0 + r.y1) / 2))
    return sorted(out, key=lambda z: -z[2])


def _wrap(s):
    s = s.strip()
    if not s:
        return s
    if re.fullmatch(r'[\w\u00b2\u00b3\u2074-\u2079.]+', s):
        return s
    return '(%s)' % s


def compose_fractions(page, toks, up=24):
    """把分数线上下字符合成 (A)/(B) token；返回 (新token列表, 分数个数)。"""
    alive = [True] * len(toks)
    made = []
    for x0, x1, y in frac_bars(page):
        cx = lambda c: (c['x0'] + c['x1']) / 2
        num = [i for i, c in enumerate(toks) if alive[i]
               and c['y1'] <= y + 1.5 and c['y0'] >= y - up
               and x0 - 3 <= cx(c) <= x1 + 3]
        den = [i for i, c in enumerate(toks) if alive[i]
               and c['y0'] >= y - 1.5 and c['y1'] <= y + up
               and x0 - 3 <= cx(c) <= x1 + 3]
        if not num or not den:
            continue
        if len({round(toks[i]['y0'], 1) for i in num}) > 2 or \
           len({round(toks[i]['y0'], 1) for i in den}) > 2:
            continue
        nt = _wrap(''.join(t['t'] for t in sorted((toks[i] for i in num), key=lambda z: z['x0'])))
        dt = _wrap(''.join(t['t'] for t in sorted((toks[i] for i in den), key=lambda z: z['x0'])))
        if not nt or not dt:
            continue
        # 带分数：分数线左侧紧贴的整数
        k = [i for i, c in enumerate(toks) if alive[i] and c['t'].isdigit()
             and x0 - 7 <= c['x1'] <= x0 + 1
             and abs((c['y0'] + c['y1']) / 2 - y) < 7]
        kt = ''.join(toks[i]['t'] for i in sorted(k, key=lambda i: toks[i]['x0']))
        tok = {
            't': ('%s %s/%s' % (kt, nt, dt)) if kt else ('%s/%s' % (nt, dt)),
            'x0': min([x0] + [toks[i]['x0'] for i in k]), 'x1': x1,
            'y0': min(toks[i]['y0'] for i in num), 'y1': max(toks[i]['y1'] for i in den),
            'size': max(toks[i]['size'] for i in num + den), 'sym': False, 'kind': 'frac',
        }
        for i in num + den + k:
            alive[i] = False
        made.append(tok)
    out = [t for i, t in enumerate(toks) if alive[i]] + made
    return out, len(made)


def layout_lines(page, up=24):
    """还原为坐标层文本行列表 [(y, text)]，已合成 (A)/(B) 分式。"""
    toks, nfrac = compose_fractions(page, char_tokens(page), up)
    if not toks:
        return [], 0
    toks.sort(key=lambda z: ((z['y0'] + z['y1']) / 2, z['x0']))
    lines = []
    for t in toks:
        yc = (t['y0'] + t['y1']) / 2
        if lines and abs(yc - lines[-1]['yc']) <= max(t['size'], lines[-1]['size']) * 0.62:
            lines[-1]['ts'].append(t)
            n = len(lines[-1]['ts'])
            lines[-1]['yc'] = (lines[-1]['yc'] * (n - 1) + yc) / n
            lines[-1]['size'] = max(lines[-1]['size'], t['size'])
        else:
            lines.append({'ts': [t], 'yc': yc, 'size': t['size']})
    out = []
    for ln in lines:
        ts = sorted(ln['ts'], key=lambda z: z['x0'])
        base = sorted(ts, key=lambda z: -z['size'])[len(ts) // 2]['size']
        base_bottom = max([z['y1'] for z in ts if z['size'] >= base * 0.9] or [ln['yc']])
        buf = []
        prev = None
        x_head = min(z['x0'] for z in ts)
        for t in ts:
            small = t['size'] < base * 0.82
            high = t['y1'] < base_bottom - base * 0.12
            tight = prev is not None and (t['x0'] - prev['x1']) < base * 0.8
            head_num = t['t'].isdigit() and (t['x0'] - x_head) < 14
            if small and high and tight and not head_num and re.fullmatch(r'[\d\w+\-]{1,4}', t['t']):
                s = ''.join(SUP.get(ch, ch) for ch in t['t'])
                buf.append(s if all(ch in SUP for ch in t['t']) else '^(%s)' % t['t'])
            else:
                buf.append(t['t'])
            prev = t
        txt = ''.join(buf).strip()
        if txt:
            out.append((round(ln['yc'], 1), txt))
    return out, nfrac


def page_text(page, up=24):
    """坐标层文本（行间换行），便于与 DB 文本做锚点匹配。"""
    lines, nf = layout_lines(page, up)
    return '\n'.join(t for _, t in lines), nf


if __name__ == '__main__':
    import sys
    import pymupdf
    p = sys.argv[1]
    pno = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    d = pymupdf.open(p)
    t, nf = page_text(d[pno - 1])
    print('页 %d 坐标层还原 %d 行，合成 %d 个分式' % (pno, len(t.splitlines()), nf))
    for i, ln in enumerate(t.splitlines()[:60], 1):
        print('%3d | %s' % (i, ln))
