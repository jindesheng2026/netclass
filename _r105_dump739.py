# -*- coding: utf-8 -*-
import csv, os, re, sqlite3
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')) if r['资源id']=='739533']
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
out=[]
for r in rows:
    d=con.execute("SELECT seq,qtype,stem,answer,analysis,images FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    out.append({'qid':r['题目id'],'seq':d['seq'],'qtype':d['qtype'],
        'stem':(d['stem'] or '').replace('\n',' / '),
        'answer':(d['answer'] or '').replace('\n',' / '),
        'ana_img':','.join(re.findall(r'【IMG:([^】]*)】',d['analysis'] or '')),
        'stem_len':len(d['stem'] or '')})
out.sort(key=lambda z:z['seq'])
fp=os.path.join(EXP,'_r105_739533_现状.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','seq','qtype','stem_len','stem','answer','ana_img']); w.writeheader(); w.writerows(out)
print('导出',len(out),'->',fp)
for o in out[:8]:
    print(o['seq'],o['qtype'],'|',o['stem'][:60],'| ans:',o['answer'][:30])
con.close()
