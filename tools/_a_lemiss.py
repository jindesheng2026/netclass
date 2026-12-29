# -*- coding: utf-8 -*-
"""① 53640 是否漏切（长条目里是否含多个答案）② 53644 缺答案题的解析值能否在 53640 全集里找到"""
import sqlite3, re

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
FW = str.maketrans({'－': '-', '＋': '+', '（': '(', '）': ')', '×': '*', '÷': '/', '＝': '=', '　': ' '})


def norm(s):
    s = (s or '').translate(FW)
    s = s.replace('原式=', '').replace('原式', '')
    s = re.sub(r'\s+', '', s)
    return s.strip('=')


a = list(con.execute('SELECT seq,stem FROM questions WHERE resource_id=53640 ORDER BY seq'))
vals = [norm(r['stem']) for r in a]
print('53640 值集合 %d 个，去重后 %d 个' % (len(vals), len(set(vals))))

print('\n=== 53640 里字符数 >12 的条目（可能两题合并）===')
for r in a:
    v = norm(r['stem'])
    if len(v) > 12:
        print('  seq%-4d %r' % (r['seq'], v))

# ② 缺答案题的解析值
q = list(con.execute('SELECT seq,stem,answer,analysis FROM questions WHERE resource_id=53644 ORDER BY seq'))
miss = [r for r in q if not (r['answer'] or '').strip()]
print('\n=== 21 条缺答案：解析值 vs 是否在 53640 全集 ===')
aset = set(vals)
extracted = []
for r in miss:
    an = (r['analysis'] or '').replace('原式', '').replace('＝', '=').replace('=', '=').strip()
    m = re.findall(r'[=＝]\s*([^\s，。；;]+)', an)
    v = norm(m[-1]) if m else ''
    ina = v in aset
    extracted.append((r['seq'], v, ina))
    print('  seq%-4d 解析值 %-14r 在53640? %s   %s' % (r['seq'], v, '是' if ina else '否',
                                                    (r['stem'] or '')[:44]))
print('\n在 53640 全集能对上的 %d / %d' % (sum(1 for x in extracted if x[2]), len(extracted)))
