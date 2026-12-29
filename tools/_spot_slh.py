import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
for rid in (None,):
    pass
rows=list(csv.DictReader(open('data/待解析_数理化_剩余.csv',encoding='utf-8-sig')))
ids=[int(r['id']) for r in rows]; ph=','.join('?'*len(ids))
for r in db.qall("select id,name from resources where id in (%s) and parse_status='parsed'"%ph, ids):
    print('='*80); print(r['name'])
    for q in db.qall("select seq,qtype,stem,answer,analysis from questions where resource_id=? order by seq limit 4",(r['id'],)):
        print('  #%s [%s] %s' % (q['seq'], q['qtype'], (q['stem'] or '')[:46].replace('\n',' ')))
        print('     答: %s' % (q['answer'] or '')[:50])
