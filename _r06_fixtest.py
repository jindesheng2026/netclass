# -*- coding: utf-8 -*-
import re

sep = re.compile(r'\s\|\s|\s\||\|\s')

def is_row(ln):
    s = (ln or '').strip()
    if s.count('|') < 2: return False
    if not (s.startswith('|') or s.endswith('|') or sep.search(s)): return False
    return True

def tableize_old(html):
    if '|' not in html: return html
    lines = html.split('\n'); out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if is_row(ln):
            j, rows = i, []
            while j < len(lines) and is_row(lines[j]):
                rows.append([c.strip() for c in lines[j].strip().strip('|').split('|')]); j += 1
            if (len(rows) >= 2 and min(len(r) for r in rows) >= 2 and max(len(r) for r in rows) <= 12):
                widths = [len(r) for r in rows]; n = max(widths)
                if len(set(widths)) > 1:
                    if not (min(widths) == n - 1 and widths[0] == n - 1):
                        out.append(ln); i += 1; continue
                    rows = [[''] + r if len(r) == n - 1 else r for r in rows]
                t = ['<table class="q-table">']
                for k, r in enumerate(rows):
                    tag = 'th' if k == 0 else 'td'
                    t.append('<tr>' + ''.join('<%s>%s</%s>' % (tag, c, tag) for c in r) + '</tr>')
                t.append('</table>'); out.append(''.join(t)); i = j; continue
        out.append(ln); i += 1
    return '\n'.join(out)

def tableize_new(html):
    if '|' not in html: return html
    lines = html.split('\n'); out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if is_row(ln):
            j, rows = i, []
            while j < len(lines) and is_row(lines[j]):
                rows.append([c.strip() for c in lines[j].split('|')]); j += 1
            if (len(rows) >= 2 and min(len(r) for r in rows) >= 2 and max(len(r) for r in rows) <= 12):
                widths = [len(r) for r in rows]; n = max(widths)
                if len(set(widths)) > 1:
                    head_empty = bool(rows[0]) and rows[0][0] == ''
                    if min(widths) == n - 1 and widths[0] == n - 1:
                        rows = [[''] + r if len(r) == n - 1 else r for r in rows]
                    elif head_empty:
                        rows = [[''] + r if len(r) < n else r for r in rows]
                    else:
                        rows = [r + [''] * (n - len(r)) for r in rows]
                t = ['<table class="q-table">']
                for k, r in enumerate(rows):
                    tag = 'th' if k == 0 else 'td'
                    t.append('<tr>' + ''.join('<%s>%s</%s>' % (tag, c, tag) for c in r) + '</tr>')
                t.append('</table>'); out.append(''.join(t)); i = j; continue
        out.append(ln); i += 1
    return '\n'.join(out)

cases = {
 "本题待填表": "（1）根据信息填表：\n产品种类 | 每天工人数（人） | 每天产量（件） | 每件利润（元）\n普通款 | | |\n升级款 | | |\n（2）当x取多少",
 "D256头空表": "| 平均数 | 中位数 | 众数\n甲 | 80 | 90\n乙 | 70 | 85",
 "绝对值算式": "解方程 |x-2|+|x-4|=6\nx=5",
 "四列齐整": "姓名 | 语文 | 数学 | 英语\n张三 | 90 | 85 | 92\n李四 | 78 | 88 | 81",
}
for name, txt in cases.items():
    print("="*8, name)
    print("OLD:", tableize_old(txt))
    print("NEW:", tableize_new(txt))
    print()
