# -*- coding: utf-8 -*-
"""卷 731505 解析版按题号回取答案/解析（dry run 先看对照）"""
import re, sqlite3, pymupdf, json

PDF = r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\华师（数学）\【华师】七上数学一课一练-新版\3.2.2 由视图到立体图形（分层练习）.pdf'
DB = r'E:\jin\netclass\data\app.db'

doc = pymupdf.open(PDF)
# 解析版从第 10 页（index 9）开始
pages = []
for i in range(9, len(doc)):
    pages.append((i + 1, doc[i].get_text('text')))
FULL = '\n'.join(t for _, t in pages)

# 按「N．」切（题号在行首，且后面不是数字，防 3.2 这类编号）
SPLIT = re.compile(r'\n\s*(\d{1,2})[．.][  ]?(?=[^0-9])')
marks = [(m.start(), int(m.group(1))) for m in SPLIT.finditer(FULL)]
print('解析版切出题号', len(marks), '前 8:', [n for _, n in marks[:8]])

blocks = {}
for k, (pos, num) in enumerate(marks):
    end = marks[k + 1][0] if k + 1 < len(marks) else len(FULL)
    txt = FULL[pos:end]
    blocks.setdefault(num, txt)   # 同号取第一段

def pick(txt):
    """从一段里拆【答案】【分析】【详解】"""
    a = re.search(r'【答案】\s*(.*?)(?=【分析】|【详解】|【点睛】|$)', txt, re.S)
    ana = re.search(r'【分析】\s*(.*?)(?=(?:【详解】|【点睛】|【答案】|$))', txt, re.S)
    det = re.search(r'【详解】\s*(.*?)(?=(?:【点睛】|【答案】|【分析】|$))', txt, re.S)
    d = re.search(r'【点睛】\s*(.*?)(?=(?:【详解】|【答案】|【分析】|$))', txt, re.S)
    ans = (a.group(1).strip() if a else '')
    ana_t = (ana.group(1).strip() if ana else '')
    det_t = (det.group(1).strip() if det else '')
    dian = (d.group(1).strip() if d else '')
    parts = [x for x in (ana_t, det_t, dian) if x]
    return ans, ' '.join(parts)

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
rows = con.execute("SELECT id, seq, qtype, stem, answer, analysis FROM questions WHERE resource_id=731505 ORDER BY seq").fetchall()
print('\n库里题数', len(rows))
plan = []
for r in rows:
    stem = (r['stem'] or '').replace('\n', ' ')
    b = blocks.get(r['seq'])
    if not b:
        print('#%s seq%s 解析版没有这个题号' % (r['id'], r['seq']))
        continue
    newans, newana = pick(b)
    # 题干前 12 字与解析段里题干文字的重合度（粗判是否同一题）
    head = re.sub(r'[\s．。，,【】]', '', stem)[:10]
    norm = re.sub(r'[\s．。，,]', '', b)
    same = head[:8] in norm
    print('\n#%s seq%-3s 同题=%s' % (r['id'], r['seq'], same))
    print('   旧答案:', (r['answer'] or '')[:36].replace('\n', ' '))
    print('   新答案:', newans[:60].replace('\n', ' '))
    print('   新解析:', newana[:70].replace('\n', ' '))
    plan.append({'id': r['id'], 'seq': r['seq'], 'old_ans': r['answer'] or '', 'new_ans': newans,
                 'old_ana': r['analysis'] or '', 'new_ana': newana, 'same': same})

out = r'E:\jin\netclass\data\export\卷731505_回填对照_20261208.json'
with open(out, 'w', encoding='utf-8') as f:
    json.dump(plan, f, ensure_ascii=False, indent=1)
print('\n对照已存', out, '条数', len(plan))
