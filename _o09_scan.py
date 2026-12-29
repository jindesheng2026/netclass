# -*- coding: utf-8 -*-
"""扫「答案出现在题干里」的当前残留（在池 + 有答案）。"""
import sqlite3, json, re, time

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=900)
c.execute('PRAGMA busy_timeout=900000')
cur = c.cursor()

QM = re.compile(r'【IMG:[^】]+】')
UNIT = re.compile(r'^(?:cm|mm|km|m|°|度|元|人|个|天|小时|分钟|千克|克|吨|米|平方|立方|倍|%|％)$')


def core(a):
    a = (a or '').strip()
    a = re.sub(r'^[（(]?\s*(?:答案|答)\s*[：:]\s*', '', a)
    a = a.strip('。．.，,；;')
    return a


def variants(ans):
    a = core(ans)
    out = set()
    if not a:
        return out
    out.add(a)
    m = re.match(r'^\$?\\?\(?([0-9]+(?:\.[0-9]+)?)', a)
    if m:
        out.add(m.group(1))
    if a.endswith('°'):
        out.add(a[:-1])
    # 括号内情况
    m2 = re.match(r'^[（(]([^）)]+)[）)]$', a)
    if m2:
        out.add(m2.group(1).strip())
    out = {x for x in out if 1 <= len(x) <= 12}
    return out


BLANK = ('＿', '_', '（', '(', '　', '＝', '=', '°', '．', '）', ')', '，', ',', '。', '：', ':')


def near(stem, v):
    for m in re.finditer(re.escape(v), stem):
        s, e = m.start(), m.end()
        left = stem[max(0, s - 3):s]
        right = stem[e:e + 3]
        if any(ch in left for ch in BLANK) or any(ch in right for ch in BLANK):
            return True
    return False


t0 = time.time()
hits = []
cnt = 0
cur2 = cur.execute("""SELECT id, resource_id, qtype, stem, answer FROM questions
WHERE pickable=1 AND has_answer=1 AND stem IS NOT NULL AND answer IS NOT NULL AND answer<>''""")
for qid, rid, qt, stem, ans in cur2:
    cnt += 1
    if not stem or '【IMG' not in stem and len(stem) > 400:
        pass
    s = QM.sub(' ', stem)
    vs = variants(ans)
    if not vs:
        continue
    for v in vs:
        if v in s and near(s, v):
            hits.append((qid, rid, qt, v, s[:120]))
            break
    if cnt % 200000 == 0:
        print('scan', cnt, 'hits', len(hits), '%.1fs' % (time.time() - t0), flush=True)

print('TOTAL scanned', cnt, 'HITS', len(hits), '%.1fs' % (time.time() - t0))
with open(r'E:\jin\netclass\data\_o09_hits.json', 'w', encoding='utf-8') as f:
    json.dump(hits, f, ensure_ascii=False)
for h in hits[:40]:
    print('-' * 30)
    print(h[0], 'rid', h[1], h[2], 'ans=', repr(h[3]))
    print(h[4])
