import os, sys, csv, re, random
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db, textkit, parser
db.connect()
rows = list(csv.DictReader(open(r'data\待解析_数理化_严格.csv', encoding='utf-8-sig')))
ids = [int(x['id']) for x in rows]
ph = ','.join('?'*len(ids))
cands = db.qall("select id,name,path,question_count,answer_count from resources where id in (%s) and parse_status='parsed' and subject='化学'" % ph, ids)
random.seed(7); random.shuffle(cands)
ok = bad = 0
for r in cands[:8]:
    lines, _ = textkit.extract_text_lines(r['path'], None, 'x', subsup=True)
    txt = [x if isinstance(x, str) else str(x) for x in lines]
    st = parser.detect_answer_start(txt)
    ansarea = '\n'.join(txt[st:]) if st else ''
    qs = db.qall("select seq,qtype,substr(stem,1,60) st,answer from questions where resource_id=? order by seq limit 60", (r['id'],))
    for q in qs:
        a = (q['answer'] or '').strip()
        if not a: continue
        if q['qtype'] in ('choice','multi') and re.fullmatch(r'[A-D]{1,4}', a):
            if a in ansarea: ok += 1
            else: bad += 1
    print('%-40s 题%3s 答%3s' % ((r['name'] or '')[:40], r['question_count'], r['answer_count']))
    for q in qs[:3]:
        print('   %s [%s] 答:%s | 题干:%s' % (q['seq'], q['qtype'], (q['answer'] or '')[:24], (q['st'] or '')[:38]))
print('\n选择题答案能在原卷答案区找到: %d 条；找不到: %d 条' % (ok, bad))
