import sys, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows=list(csv.DictReader(open('data/待解析_数理化_剩余.csv',encoding='utf-8-sig')))
ids=[int(r['id']) for r in rows]; ph=','.join('?'*len(ids))
for r in db.qall("select id,name,question_count qn,answer_count an,text_len tl,parse_status st,parse_msg,size from resources where id in (%s)"%ph, ids):
    print('%-9s 题%-3d 答%-3d 字数%-6d %-6dkB %s' % (r['st'], r['qn'] or 0, r['an'] or 0, r['tl'] or 0, (r['size'] or 0)//1024, (r['name'] or '')[:44]))
    if r['parse_msg']: print('           msg:', (r['parse_msg'] or '')[:70])
