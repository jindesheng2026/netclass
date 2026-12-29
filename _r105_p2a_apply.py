# -*- coding: utf-8 -*-
"""P2a：B04 题干残留引流剥离写库（七年级）。
用法: python _r105_p2a_apply.py dry | run --limit N | run
口径: 仅 stem；clean 后无变化不写；回库重算；旧值入 _r99_bak；RESIDUAL 命中整题排除。
"""
import sqlite3, os, csv, re, datetime, sys
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
DET=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
TRAIL=[
 re.compile(r'(初中同步资料|小学初中同步课程|小学初中资料|初中同步课程|同步资料|深圳中考升学资讯)[^\n。；;]*?(微信|加微|微|QQ)[:：]?\s*[A-Za-z0-9]*'),
 re.compile(r'更多小学初中资料联系微信[:：]?\s*\d*'), re.compile(r'小学初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'初中同步资料请加微信[:：]?\s*\d*'), re.compile(r'初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'更多深圳中考升学资讯[^\n。；;]*?微信[:：]?\s*[A-Za-z0-9]+'),
 re.compile(r'加微信[:：]?\s*\d*'), re.compile(r'加微[:：]?\s*\d*'),
 re.compile(r'微信[:：]?\s*\d{5,}'), re.compile(r'QQ[:：]?\s*\d{5,}'),
 re.compile(r'第\s*\d+(?:\s*\d+)?\s*页\s*[，,]\s*共\s*\d+(?:\s*\d+)?\s*页[^\n。；;]*'),
 re.compile(r'(微信|加微|微|QQ|信)[:：]?\s*\d{5,}'),
 re.compile(r'密封线|装订线'),
]
RESIDUAL=re.compile(r'同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*\d|第\s*\d+\s*页|QQ[:：]?\s*\d|(?<![0-9码脚])页(?![码面脚])')
def clean(text):
    out,hold=[],[]
    for line in (text or '').split('\n'):
        nl=line
        for p in TRAIL: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        if RESIDUAL.search(nl): hold.append(line.strip()[:60]); out.append(line); continue
        if nl=='': continue
        out.append(nl)
    res='\n'.join(out); res=re.sub(r'\n{3,}','\n\n',res)
    return res,hold

def main():
    mode=sys.argv[1] if len(sys.argv)>1 else 'dry'
    limit=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else None
    cand=[int(r['题目id']) for r in csv.DictReader(open(DET,encoding='utf-8-sig'))
          if r['在池']=='是' and r['桶码']=='B04_题干水印广告']
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)")
    ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    todo=[]; hold=0; unhit=0; empty=[]
    for qid in cand:
        row=cur.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
        if not row: continue
        ns,hh=clean(row['stem'] or '')
        if hh: hold+=1; continue
        if ns==(row['stem'] or ''): unhit+=1; continue
        if len(re.sub(r'\s|【IMG:[^】]*】','',ns))<6: empty.append(qid); continue
        todo.append((qid,ns))
    print(f'候选 {len(cand)} 待写 {len(todo)} 判据误报无变化 {unhit} hold排除 {hold} 删空风险 {len(empty)}')
    for qid,ns in todo[:8]: print(' ',qid,re.sub(r'\s+',' ',ns)[:80])
    if empty: print('删空风险',empty)
    if mode!='run': con.close(); return
    do=todo if limit is None else todo[:limit]
    for qid,ns in do:
        row=cur.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,'stem',row['stem'],ns,ts))
        cur.execute("UPDATE questions SET stem=? WHERE id=?",(ns,qid))
    con.commit()
    for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
        print(label,cur.execute(sql).fetchone()[0])
    con.close(); print('已写库',len(do),'题 ts',ts)

if __name__=='__main__': main()
