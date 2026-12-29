# -*- coding: utf-8 -*-
"""批次4 B01 16道核图：stem内嵌IMG文件存在性 + 选项/答案完整性。不改库。"""
import sqlite3, os, re, csv, datetime, json
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db'); MED=os.path.join(ROOT,'data','media')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
rows=[r for r in csv.DictReader(open(os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv'),encoding='utf-8-sig')) if r['在池']=='是' and r['桶码']=='B01_空题干']
IMG=re.compile(r'【IMG:([^】]+)】')
out=[]
for r in rows:
    q=con.execute("SELECT id,stem,images,options,answer,has_answer FROM questions WHERE id=?",(int(r['题目id']),)).fetchone()
    refs=IMG.findall(q['stem'] or '')
    exists=[]; missing=[]
    for ref in refs:
        fn=os.path.basename(ref)
        # media/<rid>/ 下找
        rid=r['资源id']; cand=os.path.join(MED,rid,fn)
        (exists if os.path.exists(cand) else missing).append(fn)
    opts=json.loads(q['options']) if q['options'] and q['options'].startswith('[') else []
    verdict='保留(图承载)' if exists and not missing else ('待核(图缺失)' if missing else '真空候选')
    out.append([q['id'],len(refs),len(exists),len(missing),len(opts),(q['answer'] or '')[:14],verdict,','.join(missing)])
fp=os.path.join(EXP,f'_r105_B01核图_{TODAY}.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','IMG数','存在','缺失','选项数','答案','判定','缺失文件']); w.writerows(out)
import collections
print(collections.Counter(x[6] for x in out))
for x in out: print(x[0],'IMG',x[1],'存',x[2],'缺',x[3],'opt',x[4],x[6])
print('->',fp); con.close()
