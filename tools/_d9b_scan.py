# -*- coding: utf-8 -*-
"""全库同类：以答案标记开头的题（含答案段+多题混切），分类统计（dry/apply）"""
import os, sys, json, re, sqlite3, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = os.environ.get('APPLY', '0') != '1'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
con.row_factory = sqlite3.Row
cur = con.cursor()

HEAD = "(%s)" % " OR ".join(["stem LIKE '解:%'", "stem LIKE '解：%'", "stem LIKE '答案%'",
                            "stem LIKE '【答案】%'", "stem LIKE '答:%'", "stem LIKE '答：%'",
                            "stem LIKE '分析%'", "stem LIKE '解析:%'", "stem LIKE '解析：%'",
                            "stem LIKE '证明:%'", "stem LIKE '证明：%'", "stem LIKE '点评%'",
                            "stem LIKE '思路%'", "stem LIKE '【点睛】%'"])

rows = cur.execute("SELECT id, resource_id, seq, stem, has_answer, pickable, txt_bad FROM questions WHERE " + HEAD).fetchall()
print('命中', len(rows), '题')

# 二次「解:」出现 -> 多题/多段混切
def n_jie(t):
    return len(re.findall(r'(^|\n|。|;|；)\s*解[:：]', t))

A = []   # 纯答案段（<800字、无二次解:）
B = []   # 答案段 + 多题/多段混切
C = []   # 其他（可能本来就是解答题题干？）
for r in rows:
    t = r['stem'] or ''
    L = len(t)
    nj = n_jie(t)
    titles = len(re.findall(r'第\s*\d+\s*[天讲课时节]|【例\s*\d+】|专题\s*\d+', t))
    if L >= 1500 and (nj >= 2 or titles >= 2):
        B.append((r['id'], r['resource_id'], r['seq'], L, nj, titles))
    elif L < 800 and nj <= 1 and titles <= 1:
        A.append((r['id'], r['resource_id'], r['seq'], L, nj, titles))
    else:
        C.append((r['id'], r['resource_id'], r['seq'], L, nj, titles))

for name, lst in (('A 纯答案段', A), ('B 答案+多题混切', B), ('C 待人工', C)):
    print('\n=== %s: %d 题 ===' % (name, len(lst)))
    for x in sorted(lst, key=lambda y: -y[3])[:10]:
        print('   id=%d 卷=%d seq=%d 长=%d 二次解=%d 标题=%d' % x)

print('\n--- pickable 分布 ---')
for name, lst in (('A', A), ('B', B), ('C', C)):
    ids = [x[0] for x in lst]
    if not ids:
        continue
    n = cur.execute("SELECT COUNT(*) FROM questions WHERE id IN (%s) AND pickable=1" % ','.join(map(str, ids))).fetchone()[0]
    ha = cur.execute("SELECT COUNT(*) FROM questions WHERE id IN (%s) AND has_answer=1" % ','.join(map(str, ids))).fetchone()[0]
    print('  %s: pickable=1 有 %d，has_answer=1 有 %d' % (name, n, ha))

# 卷级：卷名含答案/评分标准，且这些题占比高
print('\n--- 卷级：卷名含「答案/参考答案」且命中题数 Top ---')
vols = {}
for x in A + B:
    vols[x[1]] = vols.get(x[1], 0) + 1
top = sorted(vols.items(), key=lambda y: -y[1])[:12]
for rid, n in top:
    vol = cur.execute("SELECT name, question_count, internal_only FROM resources WHERE id=?", (rid,)).fetchone()
    print('  卷 %d %-50s 题数%s 命中%d' % (rid, (vol[0] or '')[:50], vol[1], n))

if DRY:
    print('\n[DRY] 不写库。设 APPLY=1 执行（A+B+C 三类：txt_bad=1、pickable=0）')
else:
    bak = os.path.join(BASE, 'data', 'backup', 'D9B_答案段_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    allx = A + B + C
    snap = []
    for x in allx:
        r = cur.execute("SELECT txt_bad, pickable, txt_reason FROM questions WHERE id=?", (x[0],)).fetchone()
        snap.append({'id': x[0], 'rid': x[1], 'before': dict(r)})
    json.dump(snap, open(bak, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bak, len(snap), '条')
    ids_a = [x[0] for x in A]
    ids_b = [x[0] for x in B]
    ids_c = [x[0] for x in C]
    if ids_a:
        cur.execute("""UPDATE questions SET txt_bad=1, pickable=0,
            txt_reason='题干是答案段（以「解:/答案/答:」开头、无题目主干）' WHERE id IN (%s)""" % ','.join(map(str, ids_a)))
    if ids_b:
        cur.execute("""UPDATE questions SET txt_bad=1, pickable=0,
            txt_reason='题干是答案段 + 后续多题连排（含多处「解:」/「第N天」标题），未切分' WHERE id IN (%s)""" % ','.join(map(str, ids_b)))
    if ids_c:
        cur.execute("""UPDATE questions SET txt_bad=1, pickable=0,
            txt_reason='题干是解答过程/教材说明，长度介于两类之间，按答案段处置' WHERE id IN (%s)""" % ','.join(map(str, ids_c)))
    con.commit()
    print('已写入 A %d / B %d / C %d' % (len(ids_a), len(ids_b), len(ids_c)))

    # 卷级清单：答案段占比
    vols_all = {}
    for x in A + B + C:
        vols_all[x[1]] = vols_all.get(x[1], 0) + 1
    out = os.path.join(BASE, 'data', 'export', 'D9B_答案段卷_20261210.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        import csv as _csv
        w = _csv.writer(f)
        w.writerow(['resource_id', '卷名', '题数', '答案段题数', '占比', '卷名含答案'])
        for rid, n in sorted(vols_all.items(), key=lambda y: -y[1]):
            vol = cur.execute("SELECT name, question_count FROM resources WHERE id=?", (rid,)).fetchone()
            qc = vol[1] or 0
            pct = (100.0 * n / qc) if qc else 0
            w.writerow([rid, (vol[0] or '')[:60], qc, n, '%.0f%%' % pct,
                        'Y' if re.search(r'答案|评分标准|解析', (vol[0] or '')) else ''])
    print('卷级台账', out, len(vols_all), '卷')
con.close()
