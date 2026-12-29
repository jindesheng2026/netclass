# -*- coding: utf-8 -*-
"""D257 严版：只看「题干里没有任何图形线索」的题，答案还不同 → 真错候选"""
import sqlite3, re, json, time
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
IMG = re.compile(r'【IMG:[^】]*】')
SUP = str.maketrans({'²': '2', '³': '3', '℃': 'C'})
PUNC = re.compile(r"[ \t\r\n，。、；：（）()【】\[\]“”\"'.,:;!?｜|·…\-_=＋+*/×÷%$#·]")


def nz(s):
    s = IMG.sub('', s or '').translate(SUP)
    return PUNC.sub('', s)


grp = {}
t0 = time.time()
for r in con.execute("""SELECT id, resource_id, seq, stem, answer, qtype FROM questions
                        WHERE has_answer=1 AND TRIM(COALESCE(answer,''))<>''"""):
    st = r['stem'] or ''
    if '图' in st or 'IMG' in st or '表' in st:
        continue                      # 图形/表格题排除：题干丢了图，答案自然不同
    a = nz(r['answer'])
    if not (1 <= len(a) <= 40):
        continue
    k = (r['qtype'] or '') + '|' + nz(st)[:45]
    if len(k) < 22:
        continue
    grp.setdefault(k, []).append((r['id'], (r['answer'] or '').strip(), r['resource_id'], r['seq']))

bad = []
for k, v in grp.items():
    if len(v) < 2:
        continue
    vals = {nz(x[1]) for x in v}
    if len(vals) < 2:
        continue
    if any(all(x in y or y in x for y in vals if y != x) for x in vals):
        continue                      # 一条含另一条 → 详略差异
    bad.append((k, len(v), sorted(vals), v[:3]))
print('真错候选组:', len(bad), ' 耗时 %.1fs' % (time.time() - t0))
for k, n, vals, v in bad[:15]:
    print('  %-36r n=%d 值=%s' % (k[:36], n, vals[:3]))
out = r'E:\jin\netclass\data\export\D257_同题干答案冲突_严.json'
json.dump([{'key': k, 'n': n, 'vals': vals, 'items': v} for k, n, vals, v in bad],
          open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('→', out)
