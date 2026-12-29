# -*- coding: utf-8 -*-
import re

sep = re.compile(r'\s\|\s|\s\||\|\s')
MATH_CHAR = re.compile(r'[√²³πθ∠∥⊥△∽≤≥≠≈]')
FRAC = re.compile(r'\)/\(')
TIGHT_PIPE = re.compile(r'[A-Za-z0-9]\||\|[A-Za-z0-9]')

def is_row(ln):
    s = (ln or '').strip()
    if s.count('|') < 2: return False
    if not (s.startswith('|') or s.endswith('|') or sep.search(s)): return False
    return True

def looks_math(block):
    """块内出现公式特征：根号/上标/希腊符号、分式、紧贴竖线的绝对值、密集小写变量 → 不是表。"""
    txt = "\n".join(" ".join(r) for r in block)
    if MATH_CHAR.search(txt): return True
    if FRAC.search(txt): return True
    if TIGHT_PIPE.search(txt): return True
    if len(re.findall(r'[a-z]', txt)) > 4: return True
    return False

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
                    if looks_math(rows) or n - min(widths) > 1:
                        out.append(ln); i = j; continue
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
 "本题待填表": ("（1）根据信息填表：\n产品种类 | 每天工人数（人） | 每天产量（件） | 每件利润（元）\n普通款 | | |\n升级款 | | |\n（2）当x取多少", True),
 "购物表2856": ("品名 | 单价（元） | 数量（个） | 总价（元）\n电风扇 | 320 | 4 | （）\n足球 | 109 | 5 | （）\n合计：（）元 | | |", True),
 "方案表2503": ("租车方案 | 1 | 2 | 3 | 4 | 5 | 6\n大车/辆 | | | | | |\n小车/辆 | | | | | |", True),
 "双表头19482": ("速度（km/h） | 反应距离/m | 制动距离/m | 停车距离/m\n| | 干燥 | 潮湿 | 干燥 | 潮湿 | 干燥 | 潮湿\n40 | 7 | 7 | 8 | 10 | 15 | 17", False),
 "绝对值代数9896": ("则|AB|+|BC|＝|b﹣a| √(1+(a+b)²)+ |c﹣b| √(1+(c+b)²)\n＝|b﹣a| √(1+(1)/((c+b)²))+ |c﹣b| √(1+(c+b)²)\n≥|c﹣a| √(1+(c+b)²)", False),
 "D256头空表": ("| 平均数 | 中位数 | 众数\n甲 | 80 | 90\n乙 | 70 | 85", True),
 "绝对值单行": ("解方程 |x-2|+|x-4|=6\nx=5", False),
 "四列齐整": ("姓名 | 语文 | 数学 | 英语\n张三 | 90 | 85 | 92\n李四 | 78 | 88 | 81", True),
}
for name, (txt, expect) in cases.items():
    out = tableize_new(txt)
    zhuan = "<table" in out
    ok = "✓" if (expect is None or zhuan == expect) else "✗"
    print(f"{ok} {name}: 转表={zhuan} (期望={expect})")
    if zhuan: print("   ", out[:200])
