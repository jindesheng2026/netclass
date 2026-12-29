# -*- coding: utf-8 -*-
"""53640（答案卷 719 条）与 53644（计算1000题-初一 893 题/872 答案）序列比对"""
import sqlite3, re, difflib, json, collections

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

FW = str.maketrans({'－': '-', '＋': '+', '（': '(', '）': ')', '×': '*', '÷': '/',
                    '／': '/', '　': ' ', '＝': '=', '—': '-', '−': '-'})


def norm(s):
    s = (s or '').translate(FW)
    s = s.replace('原式=', '').replace('原式', '')
    s = re.sub(r'\s+', '', s)
    s = s.strip('=')
    return s


a = list(con.execute('SELECT seq,stem,answer FROM questions WHERE resource_id=53640 ORDER BY seq'))
b = list(con.execute('SELECT seq,stem,answer FROM questions WHERE resource_id=53644 ORDER BY seq'))
A = [norm(r['stem']) for r in a]
B = [norm(r['answer']) for r in b]
print('A(答案卷) %d 条，B(题目卷) %d 条' % (len(A), len(B)))
print('A 空值 %d，B 空值 %d' % (sum(1 for x in A if not x), sum(1 for x in B if not x)))

sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
print('\n相似度 ratio = %.3f' % sm.ratio())
blocks = sm.get_matching_blocks()
print('匹配块 %d 个，匹配元素 %d / %d(%.1f%%)' % (
    len([x for x in blocks if x.size]), sm.matching_blocks and sum(x.size for x in blocks),
    len(A), 100.0 * sum(x.size for x in blocks) / max(1, len(A))))
for bl in blocks:
    if bl.size >= 3:
        print('  A[%d:%d] ↔ B[%d:%d]  共 %d 条连续一致' % (bl.a, bl.a + bl.size, bl.b, bl.b + bl.size, bl.size))

# B 里空答案的题，看能否通过块映射找到 A 的对应
empty_b = [i for i, x in enumerate(B) if not x]
print('\nB 里缺答案的题 %d 条，seq=%s' % (len(empty_b), [b[i]['seq'] for i in empty_b][:30]))

mapped = {}
for bl in blocks:
    if bl.size == 0:
        continue
    for k in range(bl.size):
        mapped[bl.b + k] = bl.a + k
print('可映射到 A 的 B 题数 %d / %d' % (len(mapped), len(B)))
hit = [i for i in empty_b if i in mapped]
print('缺答案且能映射的 %d 条：' % len(hit))
for i in hit[:15]:
    print('  B seq%-4d → A seq%-4d 答案 %r' % (b[i]['seq'], a[mapped[i]]['seq'], norm(a[mapped[i]]['stem'])))

json.dump(dict(mapped={str(k): v for k, v in mapped.items()},
               empty_b=[b[i]['seq'] for i in empty_b],
               ratio=sm.ratio()), open(r'E:\jin\netclass\data\export\_map_53640_53644.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('\n映射 → data\\export\\_map_53640_53644.json')
