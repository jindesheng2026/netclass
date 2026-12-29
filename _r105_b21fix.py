# -*- coding: utf-8 -*-
"""B21 高置信回填：answer=【知识点】标签 -> kp=知识点, answer=解析结论。
仅在池高置信(fill/显式故答案为/干净结论)。dry 出清单，run 备份 _r99_bak 后写库。
用法: python _r105_b21fix.py dry | run
"""
import sqlite3, os, csv, re, datetime, argparse
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
ANS=re.compile(r'故答案为|答案为')
ANSVAL=re.compile(r'(?:故答案为|答案为)\s*[:：]?\s*([^\n。；;】]*)')
KP=re.compile(r'【知识点】\s*(.*)')
SAFE=re.compile(r'^[A-Da-d0-9°±=.,/\-()（）xy-zαβ∠∶ ]+$')
IMG=re.compile(r'【IMG:[^】]*】'); CJK=re.compile(r'[一-鿿]')
GARB=re.compile(r'[ìíîï£çæöèøéùëûêúÄÅ�]')
OPT_RE=re.compile(r'[A-Da-d]．\s*[A-Da-d]．')

def load():
    rows=[r for r in csv.DictReader(open(os.path.join(EXP,f'_r105_B21复核_{TODAY}.csv'),encoding='utf-8-sig'))
          if r['在池']=='是' and r['判定']=='高置信可回填']
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    todo=[]; skip=[]
    for r in rows:
        q=int(r['题目id'])
        d=con.execute("SELECT answer,kp,analysis,stem,qtype,has_answer,pickable,is_final,COALESCE(opts_bad,0) ob,dup_of FROM questions q LEFT JOIN resources rr ON q.resource_id=rr.id WHERE q.id=?",(q,)).fetchone()
        if not d: continue
        if not(d['has_answer']==1 and d['pickable']==1 and d['is_final']==1 and d['ob']==0 and d['dup_of'] is None):
            skip.append((q,'不在池')); continue
        if 'fill' not in (d['qtype'] or '').lower(): skip.append((q,'非fill')); continue
        if OPT_RE.search(d['stem'] or ''): skip.append((q,'题干含选项')); continue
        m=ANSVAL.search(d['analysis'] or '')
        if not m: skip.append((q,'无答案标记')); continue
        c=IMG.sub('',m.group(1)).strip(' ．.。,，:：')
        if not c or len(c)>15 or GARB.search(c) or CJK.search(c) or IMG.search(c) or not SAFE.match(c) or not re.search(r'[0-9A-Za-z°]',c):
            skip.append((q,'结论不干净:'+c[:12])); continue
        kp=''
        km=KP.search(d['answer'] or '')
        if km: kp=km.group(1).strip()
        todo.append((q,d['answer'],d['kp'],kp,c))
    con.close(); return todo,skip

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('mode',nargs='?',default='dry'); a=ap.parse_args()
    todo,skip=load()
    print('回填候选',len(todo),' 跳过',len(skip))
    for q,ans,kpold,kp,concl in todo[:15]:
        print(f" #{q} kp=[{kp[:20]}] answer=[{concl}]")
    if skip[:10]: print('跳过样例:',skip[:10])
    fp=os.path.join(EXP,f'_r105_B21回填候选_{TODAY}.csv')
    with open(fp,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['题目id','原answer','现kp','新kp','回填结论'])
        for q,ans,kpold,kp,concl in todo: w.writerow([q,ans,kpold,kp,concl])
    print('->',fp)
    if a.mode!='run': return
    con=sqlite3.connect(DB); cur=con.cursor()
    ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    for q,ans,kpold,kp,concl in todo:
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(q,'answer',ans,concl,ts))
        if kpold is None and kp:
            cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(q,'kp',kpold,kp,ts))
            cur.execute("UPDATE questions SET kp=? WHERE id=?",(kp,q))
        cur.execute("UPDATE questions SET answer=? WHERE id=?",(concl,q))
    con.commit()
    for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
        print(label,cur.execute(sql).fetchone()[0])
    con.close(); print('已回填',len(todo),'题 ts',ts)

if __name__=='__main__': main()
