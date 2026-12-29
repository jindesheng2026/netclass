# -*- coding: utf-8 -*-
"""D257 扫描收紧版：把 IMG 标记、图片名、标点全部剥掉后再比，去掉同源双版本造成的假阳性"""
import sqlite3, re, json, time
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

IMG = re.compile(r'【IMG:[^】]*】')
PUNC = re.compile(r"[ \t\r\n，。、；：（）()【】\[\]“”\"'.,:;!?｜|·…\-_=＋+*/×÷%$#·]")


def norm(s, keep_digits=True):
    s = IMG.sub('', s or '')
    s = PUNC.sub('', s)
    return s


# ---------- 扫描 2（收紧） ----------
print('=== 同题干 × 答案真的不同 ===')
t0 = time.time()
grp = {}
for r in con.execute("""SELECT id, resource_id, seq, stem, answer, qtype FROM questions
                        WHERE has_answer=1 AND TRIM(COALESCE(answer,''))<>''"""):
    a = norm(r['answer'])
    st = norm(r['stem'])
    if len(st) < 12 or len(a) < 1 or len(a) > 60:
        continue  # 只看短答案：客观题/填空，长解析不参与
    grp.setdefault((r['qtype'] or '') + '|' + st[:50], []).append(
        (r['id'], (r['answer'] or '').strip(), r['resource_id'], r['seq']))

bad = []
for k, v in grp.items():
    if len(v) < 2:
        continue
    vals = {norm(x[1]) for x in v}
    if len(vals) < 2:
        continue
    # 排除互相包含（一条是另一条的超集，常是同题多版本写得详略不同）
    if any(all(a in b or b in a for a in vals for b in vals if a != b) for _ in [0]):
        continue
    bad.append((k, len(v), v[:4], sorted(vals)))
print('  收紧后命中：', len(bad), '组  耗时 %.1fs' % (time.time() - t0))
for k, n, v, vals in bad[:12]:
    print('  %-34r n=%d 值=%s' % (k[:34], n, vals[:3]))

# ---------- 扫描 1（收紧：0.9 0.03 这种被压成 0.90.03） ----------
print('\n=== 分式/小数点撞车（0.90.03 型）===')
P = re.compile(r'\d{1,2}\.\d\d?\d{1,2}\.\d')
hit = []
t0 = time.time()
for r in con.execute("""SELECT id, resource_id, seq, substr(stem,1,90) s FROM questions
                        WHERE pickable=1 AND txt_bad IS NULL"""):
    s = IMG.sub('', r['s'] or '')
    if P.search(s) and not re.search(r'0123|刻度|接线柱', s):
        hit.append((r['id'], r['resource_id'], r['seq'], s[:70]))
print('  命中', len(hit), '条  耗时 %.1fs' % (time.time() - t0))
for x in hit[:8]:
    print('   ', x)

out = r'E:\jin\netclass\data\export\D257_同类扫描_收紧.json'
json.dump({'同题干答案不同': [{'key': k, 'n': n, 'vals': vals, 'items': v} for k, n, v, vals in bad],
           '小数点撞车': hit}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n明细 →', out)
