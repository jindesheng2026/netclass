import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db, parser
db.connect()
rows=list(csv.DictReader(open('data/待解析_数理化_剩余.csv',encoding='utf-8-sig')))
ids=[int(r['id']) for r in rows]; ph=','.join('?'*len(ids))
for r in db.qall("select id,name,path,ext from resources where id in (%s) and parse_status='failed'"%ph, ids):
    txt = parser.read_text(r['path'], r['ext']) if hasattr(parser,'read_text') else ''
    print('='*80); print(r['name']); print('抽出字符数', len(txt or ''))
    lines=[l.strip() for l in (txt or '').split('\n') if l.strip()]
    for l in lines[:25]: print('  |', l[:90])
