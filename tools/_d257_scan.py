# -*- coding: utf-8 -*-
"""D257 配套：① 页面验收（红标/答案）② 全库两类同类扫描（只计数，不改库）

扫描 1  分式/方程组丢行：题干里出现「数字.数字.数字」这种两个小数撞在一起，
        或「数字.数字 数字.数字」——公式图没抽成文字，上下行黏连。
扫描 2  同题干答案不一致：同一题干（归一化后）在不同题里答案不同 → 至少一条错。
"""
import sqlite3, re, sys, json, time
sys.path.insert(0, r'E:\jin\netclass')
DB = r'E:\jin\netclass\data\app.db'

# ---------- ① 页面验收 ----------
import app as A
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
html = c.get('/paper/53644').get_data(as_text=True)
print('=== 53644 页面 ===')
print('  红标(题干残缺) 提示出现：', html.count('题干残缺'))
print('  「待补答案」：', html.count('待补答案'))
print('  统计句：', re.search(r'已解析[^<]*', html).group(0))
for qid in (1160961, 1160963, 1161541):
    h = c.get('/q/%d' % qid).get_data(as_text=True)
    seg = '有答案' if '>有答案<' in h else ('待补答案' if '待补答案' in h else '?')
    print('  /q/%d → %s  (解析段长度 %d)' % (qid, seg, len(h)))

# ---------- ② 全库扫描 ----------
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
NORM = re.compile(r'[\s，。、；：（）()【】\[\]“”"\'\.,:;!?0-9a-zA-Z＋\-－=*×÷/√^%$]+')


def norm(s):
    return NORM.sub('', s or '')[:60]


print('\n=== 扫描 1：分式/方程组丢行 ===')
# 两个小数紧贴（0.90.03）或「数.数 数.数」
P1 = re.compile(r'\d\.\d{1,2}\d\.\d')
P2 = re.compile(r'\d\.\d{1,2}[＋\-－]\d\.\d{1,2}\d\.\d')
hit1 = []
t0 = time.time()
rows = con.execute("""SELECT id, resource_id, seq, substr(stem,1,120) s, txt_bad
                      FROM questions WHERE pickable=1 AND stem LIKE '%.%.%' """)
for r in rows:
    s = r['s'] or ''
    if P1.search(s) or P2.search(s):
        hit1.append((r['id'], r['resource_id'], r['seq'], s[:80]))
print('  命中', len(hit1), '条（在池）  耗时 %.1fs' % (time.time() - t0))
for x in hit1[:6]:
    print('   ', x)

print('\n=== 扫描 2：同题干答案不一致 ===')
t0 = time.time()
rows = con.execute("""SELECT id, resource_id, seq, stem, answer, qtype FROM questions
                      WHERE has_answer=1 AND TRIM(COALESCE(answer,''))<>'' """)
grp = {}
for r in rows:
    k = (r['qtype'] or '') + '|' + norm(r['stem'])
    if len(k) < 25:
        continue
    grp.setdefault(k, []).append((r['id'], r['answer'].strip(), r['resource_id'], r['seq']))

bad = []
for k, v in grp.items():
    if len(v) < 2:
        continue
    vals = {a for _, a, _, _ in v}
    if len(vals) > 1:
        bad.append((k[:40], len(v), v[:3]))
print('  同题干（归一化 60 字）× 答案不同：', len(bad), '组  耗时 %.1fs' % (time.time() - t0))
for k, n, v in bad[:10]:
    print('   %-42r n=%d %s' % (k, n, v))

out = r'E:\jin\netclass\data\export\D257_同类扫描.json'
json.dump({'分式丢行': hit1, '同题干答案不一致': [{'key': k, 'n': n, 'items': v} for k, n, v in bad]},
          open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n明细 →', out)
