# -*- coding: utf-8 -*-
r"""pick_highval.py —— 生成"值得视觉重做"的卷清单（有配套答案 + 真试卷 + 题量适中）"""
import sqlite3, os, re, csv, difflib

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\视觉重做候选_20261205.csv'

SZ = ('深圳', '福田', '南山', '罗湖', '宝安', '龙岗', '龙华', '光明', '坪山', '盐田', '大鹏')
BAD = ('知识点', '复习提纲', '讲义', '提纲', '教案', '课件', '说明', '目录', '计划')
ans_re = re.compile(r'答\s*案|参考答案|解析|详解')


def norm(s):
    s = re.sub(r'\.(pdf|docx?|PDF|DOCX?)$', '', s)
    s = re.sub(r'[（(【\[].*?[)）】\]]', '', s)
    for w in ('参考答案', '答案', '解析', '详解', '试卷', '原卷', '学生版', '教师版', '考试版'):
        s = s.replace(w, '')
    return re.sub(r'\s+', '', s)


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("""select id,path,name,stage,grade,subject,question_count,quality,parse_status
                    from resources
                    where coalesce(trim(stage),'') in ('小学','初中')
                      and coalesce(trim(dup_of),'')=''
                      and coalesce(internal_only,0)=0
                      and parse_status in ('noanswer','failed','parsed')""").fetchall()
print('池内主卷：%d' % len(rows))

dirs = {}
out = []
for r in rows:
    name = r['name'] or ''
    if any(b in name for b in BAD):
        continue
    n = r['question_count'] or 0
    if not (8 <= n <= 40):
        continue
    d = os.path.dirname(r['path'])
    if d not in dirs:
        try:
            dirs[d] = [f for f in os.listdir(d) if ans_re.search(f) and f.lower().endswith(('.pdf', '.doc', '.docx'))]
        except Exception:
            dirs[d] = []
    stem = norm(name)
    if len(stem) < 6:
        continue
    best, bs = None, 0.0
    for f in dirs[d]:
        if f == os.path.basename(r['path']):
            continue
        s = difflib.SequenceMatcher(None, stem, norm(f)).ratio()
        if s > bs:
            bs, best = s, f
    if not best or bs < 0.72:
        continue
    cand = [best]
    sz = '深圳' if any(x in name or x in r['path'] for x in SZ) else ''
    # 优先级：深圳真题 3 / 有年级学科 2 / 其他 1
    pri = 3 if sz else 1
    if r['grade'] and r['subject']:
        pri += 1
    out.append((pri, r['id'], name[:60], r['grade'] or '', r['subject'] or '', n,
                r['quality'], r['parse_status'], sz, cand[0][:60], r['path'], round(bs, 2)))

out.sort(key=lambda x: (-x[0], -x[5]))
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['优先级', '卷id', '卷名', '年级', '学科', '题数', '质量分', '状态', '地区', '配套答案文件', '路径', '匹配度'])
    w.writerows(out)
print('候选 %d 卷 / %d 题 -> %s' % (len(out), sum(x[5] for x in out), OUT))

import collections
print('\n优先级分布：')
for k, v in sorted(collections.Counter(x[0] for x in out).items(), reverse=True):
    print('  优先级%d：%d 卷 / %d 题' % (k, v, sum(x[5] for x in out if x[0] == k)))
print('\n深圳卷 %d 卷 / %d 题' % (sum(1 for x in out if x[8]), sum(x[5] for x in out if x[8])))
print('\n前 10 条：')
for x in out[:10]:
    print('  P%d %-7d %2d题 %-4s %s | 答案:%s' % (x[0], x[1], x[5], x[4], x[2][:34], x[9][:30]))
c.close()
