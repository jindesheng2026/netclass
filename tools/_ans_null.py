# -*- coding: utf-8 -*-
"""B 档：置空 —— 值本身是图 / 是别的题 / 是题干，文本层没有本题答案。
   默认 dry；--apply 才写（answer=NULL, has_answer=0，重算卷级 answer_count）。
"""
import sys, os, re, csv, json, time, glob, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
EXP = r'E:\jin\netclass\data\export'
BAK = r'E:\jin\netclass\data\backup'
ts = time.strftime('%Y%m%d_%H%M%S')
out_csv = os.path.join(EXP, '答案置空_%s%s.csv' % (ts, '' if APPLY else '_dry'))

# B 档：值是空壳 / 是别的题 / 是题干 / 是解析正文（没有可定位的答案值）
B_REASONS = ('小问空壳', '小问缺值', '括号不闭合', '题干回显', '以题号开头',
             '整卷答案表', '解析正文开头', '选择无字母')
# 暂不置空：值里有真答案句子但多小问/带解析，留给 A2 拼接或人工（D66）
HOLD_REASONS = ('过程塞入', '选择超20字')
# C 档：不能机器置空
C_SUBJECTS = ('语文', '英语')


def fam(why):
    return '过程塞入' if why.startswith('超长含过程') else why


def is_c(row):
    if row['学科'] in C_SUBJECTS:
        return 'C学科(语文/英语)'
    if row['qtype'] == 'judge':
        return 'C判断整句'
    if '【IMG' in row['答案'] or '【FIG' in row['答案']:
        return 'C含图'
    if fam(row['拒收原因']) in HOLD_REASONS:
        return 'HOLD待拼接'
    if fam(row['拒收原因']) not in B_REASONS:
        return 'C未归类'
    if re.fullmatch(r'\d{1,3}[．.]\d{1,3}', (row['答案'] or '').strip(' ．.、\u3000')):
        return 'C纯小数(误判)'
    return None


con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
detail = sorted(glob.glob(os.path.join(EXP, '全库答案形态体检_*.csv')))[-1]
print('体检明细：%s' % os.path.basename(detail))

items, cstat, by_reason = [], {}, {}
with open(detail, encoding='utf-8-sig', newline='') as f:
    for row in csv.DictReader(f):
        c = is_c(row)
        if c:
            cstat[c] = cstat.get(c, 0) + 1
            continue
        qid = int(row['qid'])
        items.append({'qid': qid, 'rid': int(row['rid']), 'seq': row['seq'], 'qtype': row['qtype'],
                      'old': row['答案'], 'reason': fam(row['拒收原因'])})
        by_reason[fam(row['拒收原因'])] = by_reason.get(fam(row['拒收原因']), 0) + 1

print('\n候选（置空）%d 条' % len(items))
for k, v in sorted(by_reason.items(), key=lambda t: -t[1]):
    print('  %-10s %5d' % (k, v))
print('\n排除（转 C 档）%d 条' % sum(cstat.values()))
for k, v in sorted(cstat.items(), key=lambda t: -t[1]):
    print('  %-16s %5d' % (k, v))

rids = {}
for it in items:
    rids[it['rid']] = rids.get(it['rid'], 0) + 1
print('\n涉及 %d 卷，头部：' % len(rids))
for rid, n in sorted(rids.items(), key=lambda t: -t[1])[:10]:
    nm = con.execute('SELECT name,subject FROM resources WHERE id=?', (rid,)).fetchone()
    print('  %-7s %3d  %-4s %s' % (rid, n, (nm['subject'] if nm else ''), (nm['name'] if nm else '')[:34]))

with open(out_csv, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', 'seq', 'qtype', '原答案', '拒收原因'])
    for it in items:
        w.writerow([it['qid'], it['rid'], it['seq'], it['qtype'],
                    (it['old'] or '')[:160].replace('\n', ' '), it['reason']])
print('清单 -> %s' % out_csv)

print('\n每类抽样 5 条：')
for r in sorted(by_reason, key=lambda k: -by_reason[k]):
    print('  [%s]' % r)
    got = 0
    for it in items:
        if it['reason'] == r:
            print('     %-8s %r' % (it['qid'], (it['old'] or '')[:70].replace('\n', ' ')))
            got += 1
            if got >= 5:
                break

if not APPLY:
    print('\n[dry] 未写库。')
    sys.exit(0)

bakf = os.path.join(BAK, '答案置空_%s.json' % ts)
json.dump({'items': items, 'scope': 'B档：answer=NULL + has_answer=0'}, open(bakf, 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('\n备份 -> %s' % bakf)

now = time.strftime('%Y-%m-%d %H:%M:%S')
con.execute('CREATE TABLE IF NOT EXISTS quality_flags (qid INTEGER, rid INTEGER, flag TEXT, sev TEXT, '
            'detail TEXT, detected_at TEXT, source TEXT, active INTEGER, PRIMARY KEY(qid, flag))')
for it in items:
    con.execute('UPDATE questions SET answer=NULL, has_answer=0 WHERE id=?', (it['qid'],))
    con.execute('INSERT OR REPLACE INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active) '
                'VALUES (?,?,?,?,?,?,?,?)',
                (it['qid'], it['rid'], 'answer_nulled', 'warn',
                 '%s | %s' % (it['reason'], (it['old'] or '')[:60]), now, 'D66', 1))
con.commit()
print('已置空 %d 条' % len(items))

for rid in rids:
    con.execute('UPDATE resources SET answer_count=(SELECT COUNT(*) FROM questions '
                'WHERE resource_id=? AND has_answer=1 AND COALESCE(opts_bad,0)=0) WHERE id=?', (rid, rid))
con.commit()
print('已重算 %d 卷的 answer_count' % len(rids))

left = con.execute('SELECT COUNT(*) c FROM questions WHERE answer IS NOT NULL AND length(answer)>0').fetchone()['c']
print('全库有答案题：604743 -> %d' % left)
bad = 0
for it in items:
    q = con.execute('SELECT answer,has_answer FROM questions WHERE id=?', (it['qid'],)).fetchone()
    if q['answer'] is not None or (q['has_answer'] or 0) != 0:
        bad += 1
print('回读校验：%d 条，未置空 %d 条' % (len(items), bad))
con.close()
