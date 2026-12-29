# -*- coding: utf-8 -*-
"""核查 P3 候选题 media 图存在性与尺寸。"""
import sqlite3, os, csv, re, datetime
from PIL import Image
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db'); MED=os.path.join(ROOT,'data','media')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
IMG=re.compile(r'【IMG:([^】]*)】')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
ids=[2173577,2202086,2202095,2209627,2209800,2209932,2210129,2210134,2211053,2211066,2213941,2221318,2223757,2224219,2224760,2224801]
for qid in ids:
    row=con.execute("SELECT resource_id,qtype,stem,options,answer,analysis,images FROM questions WHERE id=?",(qid,)).fetchone()
    refs=IMG.findall((row['stem'] or '')+(row['options'] or '')+(row['answer'] or '')+(row['analysis'] or '')+(row['images'] or ''))
    info=[]
    for ref in refs:
        fn=os.path.basename(ref)
        p=os.path.join(MED,str(row['resource_id']),fn)
        if os.path.exists(p):
            try:
                im=Image.open(p); info.append(f'{fn}:{im.size[0]}x{im.size[1]}')
            except Exception as e:
                info.append(f'{fn}:ERR')
        else:
            info.append(f'{fn}:MISS')
    print(qid, row['qtype'], f'rid{row["resource_id"]}', '图', len(refs), ' | '.join(info))
con.close()
