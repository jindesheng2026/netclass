import sys, os, csv, random
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db, parser
db.connect()
rows=[r for r in csv.DictReader(open('data/待解析_语文英语_文档批.csv',encoding='utf-8-sig'))]
random.seed(7)
pick=random.sample(rows,3)
for r in pick:
    rid=int(r['id'])
    res=db.q1('select * from resources where id=?',(rid,))
    print('='*90); print(res['name'], '| 题', res['question_count'], '答', res['answer_count'])
    qs=db.qall('select seq,qtype,stem,answer from questions where resource_id=? order by seq limit 6',(rid,))
    for q in qs:
        print('  #%s [%s] %s' % (q['seq'], q['qtype'], (q['stem'] or '')[:36].replace('\n',' ')))
        print('      答: %s' % (q['answer'] or '')[:70].replace('\n',' '))
    # 原文尾部（答案区）
    try:
        txt = parser.extract_text(res) if hasattr(parser,'extract_text') else ''
    except Exception as e:
        txt = ''
    lines=[l.strip() for l in (txt or '').split('\n') if l.strip()]
    print('  --- 原文末尾 18 行 ---')
    for l in lines[-18:]: print('   ', l[:100])
