# -*- coding: utf-8 -*-
"""通用 clean 桶写库：仅 B04/B04b/B05；B13 串大题整桶转人工不自动写。
用法: python _r105_clean_apply.py --grade 八 dry | run --limit N | run
口径: 回库重算新值；旧值入 _r99_bak；RESIDUAL 命中整题排除；不删空题干。
"""
import sqlite3, os, csv, re, datetime, argparse, sys
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
GT={'七':'G7','八':'G8','九':'G9'}
TRAIL=[
 re.compile(r'(初中同步资料|小学初中同步课程|小学初中资料|初中同步课程|同步资料|深圳中考升学资讯|政策、资讯)[^\n。；;]*?(微信|加微|微|QQ|王老师)[:：]?\s*[A-Za-z0-9]*'),
 re.compile(r'更多小学初中资料联系微信[:：]?\s*\d*'), re.compile(r'小学初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'初中同步资料请加微信[:：]?\s*\d*'), re.compile(r'初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'更多深圳中考升学资讯[^\n。；;]*?微信[:：]?\s*[A-Za-z0-9]+'),
 re.compile(r'加微信[:：]?\s*\d*'), re.compile(r'加微[:：]?\s*\d*'),
 re.compile(r'微信[:：]?\s*[A-Za-z0-9]{5,}'), re.compile(r'QQ[:：]?\s*\d{5,}'),
 re.compile(r'第\s*\d+(?:\s*\d+)?\s*页\s*[，,]\s*共\s*\d+(?:\s*\d+)?\s*页[^\n。；;]*'),
 re.compile(r'(微信|加微|微|QQ|信)[:：]?\s*\d{5,}'), re.compile(r'密封线|装订线'),
 re.compile(r'日期[:：][^\n]*'), re.compile(r'用户[:：][^\n]*'), re.compile(r'邮箱[:：][^\n]*'), re.compile(r'学号[:：][^\n]*'),
]
RESIDUAL=re.compile(r'同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*[A-Za-z0-9]{5,}|第\s*\d+\s*页|QQ[:：]?\s*\d|(?<![0-9码脚])页(?![码面脚])|日期[:：]|用户[:：]|邮箱[:：]|学号[:：]|王老师|政策、资讯|模拟考试|本大题共|满分\s*\d+\s*分|选择题（本大题|解答题（本大题|解答題')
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
    ap=argparse.ArgumentParser(); ap.add_argument('--grade',required=True,choices=['七','八','九'])
    ap.add_argument('mode',nargs='?',default='dry'); ap.add_argument('--limit',type=int)
    a=ap.parse_args(); g=GT[a.grade]
    det=os.path.join(EXP,f'_r105_{g}病害明细_{TODAY}.csv')
    cand={}
    for r in csv.DictReader(open(det,encoding='utf-8-sig')):
        if r['在池']=='是' and r['桶码'] in ('B04_题干水印广告','B05_页脚卷名'):
            cand.setdefault(int(r['题目id']),r['桶码'])
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)")
    ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    todo=[]; hold=0; unhit=0; empty=[]; per={}
    for qid,b in sorted(cand.items()):
        row=cur.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        if not row: continue
        fld='analysis' if b=='B04b_解析引流尾行' else 'stem'
        ns,hh=clean(row[fld] or '')
        if hh: hold+=1; continue
        old=row[fld] or ''
        if ns==old: unhit+=1; continue
        if len(re.sub(r'\s|【IMG:[^】]*】','',ns))<6: empty.append((qid,fld)); continue
        todo.append((qid,b,fld,ns)); per[b]=per.get(b,0)+1
    print(f'{a.grade} 候选 {len(cand)} 待写 {len(todo)} 无变化 {unhit} hold {hold} 删空 {len(empty)} 分桶 {per}')
    for qid,b,fld,ns in todo[:8]: print(' ',qid,b,fld,re.sub(r'\s+',' ',ns)[:70])
    if empty: print('删空',empty)
    if a.mode!='run': con.close(); return
    do=todo if a.limit is None else todo[:a.limit]
    for qid,b,fld,ns in do:
        row=cur.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,fld,row[fld],ns,ts))
        cur.execute(f"UPDATE questions SET {fld}=? WHERE id=?",(ns,qid))
    con.commit()
    for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
        print(label,cur.execute(sql).fetchone()[0])
    con.close(); print('已写库',len(do),'题 ts',ts)

if __name__=='__main__': main()
