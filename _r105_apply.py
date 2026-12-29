# -*- coding: utf-8 -*-
"""P1 剥离批量写库（七年级 B05/B04b/B13）。
用法:
  python _r105_apply.py dry            # 只列出待写，不 commit
  python _r105_apply.py run --limit 50  # 小批试跑，备份后写库并 commit
  python _r105_apply.py run            # 全量
口径: hold 题（剥离不干净）整题排除；回库重算新值，不信任 CSV 文本；只改 stem/analysis。
"""
import sqlite3, os, csv, re, datetime, sys
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
DET=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
HOLD=os.path.join(EXP,f'_r105_P1转回源剥离不干净_{TODAY}.csv')

TRAIL=[
    re.compile(r'更多小学初中资料联系微信[:：]?\s*\d*'),
    re.compile(r'小学初中同步课程联系微信[:：]?\s*\d*'),
    re.compile(r'初中同步资料请加微信[:：]?\s*\d*'),
    re.compile(r'初中同步课程联系微信[:：]?\s*\d*'),
    re.compile(r'更多深圳中考升学资讯[^\n。；;]*?微信[:：]?\s*[A-Za-z0-9]+'),
    re.compile(r'加微信[:：]?\s*\d*'),
    re.compile(r'微信[:：]?\s*\d{5,}'),
    re.compile(r'QQ[:：]?\s*\d{5,}'),
    re.compile(r'第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页[^\n。；;]*'),
    re.compile(r'密封线|装订线'),
]
SECTION=re.compile(r'^\s*[一二三四五六七八九十百]+\s*[、．.]\s*(解答题|选择题|填空题|计算题|综合题|阅读题|实验题|探究题|创新作业|计算能力每日一练|综合创新作业|基础演练|能力提升|应用题|证明题)[^\n]*$')
SECTION2=re.compile(r'^\s*[一二三四五六七八九十]+\s*[、．.]\s*(选择|填空|计算|解答|判断|作图|操作|应用|阅读|实验|简答|综合|分析|探究)[^\n]*(小题|题|分)[^\n]*$')
SCORE=re.compile(r'^\s*\d+\s*分[。.]?\s*$')
RESIDUAL=re.compile(r'第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页|同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*\d')

def clean(text, drop_section):
    out, hold = [], []
    for line in (text or '').split('\n'):
        if drop_section and (SECTION.match(line) or SECTION2.match(line)):
            continue
        nl=line
        for p in TRAIL: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        if RESIDUAL.search(nl):
            hold.append(line.strip()[:60]); out.append(line); continue
        if nl=='': continue
        if drop_section and SCORE.match(nl): continue
        out.append(nl)
    res='\n'.join(out); res=re.sub(r'\n{3,}','\n\n',res)
    return res, hold

def main():
    mode = sys.argv[1] if len(sys.argv)>1 else 'dry'
    limit = int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else None
    hold_ids=set()
    if os.path.exists(HOLD):
        for r in csv.DictReader(open(HOLD,encoding='utf-8-sig')):
            hold_ids.add(int(r['题目id']))
    cand={}
    for r in csv.DictReader(open(DET,encoding='utf-8-sig')):
        if r['在池']!='是': continue
        if r['桶码'] in ('B05_页脚卷名','B04b_解析引流尾行','B13_题干串下一大题'):
            cand.setdefault(int(r['题目id']), r['桶码'])
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS _r99_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)")
    ts=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    todo=[]; skipped_hold=0
    for qid,b in sorted(cand.items()):
        if qid in hold_ids: skipped_hold+=1; continue
        row=cur.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        if not row: continue
        drop_sec = b=='B13_题干串下一大题'
        fields={}
        if b in ('B05_页脚卷名','B13_题干串下一大题'):
            ns,hh=clean(row['stem'],drop_sec)
            if hh: skipped_hold+=1; continue
            if ns!=(row['stem'] or ''): fields['stem']=ns
        if b=='B04b_解析引流尾行':
            na,hh=clean(row['analysis'],False)
            if hh: skipped_hold+=1; continue
            if na!=(row['analysis'] or ''): fields['analysis']=na
        if fields: todo.append((qid,b,fields))
    print(f'候选 {len(cand)}  hold排除 {skipped_hold}  待写 {len(todo)} 题')
    for qid,b,fields in todo[:10]:
        print(' ',qid,b,list(fields))
    if mode!='run':
        con.close(); return
    do = todo if limit is None else todo[:limit]
    for qid,b,fields in do:
        row=cur.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        for fld,new in fields.items():
            old=row[fld]
            cur.execute("INSERT INTO _r99_bak(id,field,old,new,ts) VALUES(?,?,?,?,?)",(qid,fld,old,new,ts))
            cur.execute(f"UPDATE questions SET {fld}=? WHERE id=?",(new,qid))
    con.commit()
    for label,sql in [("total","SELECT COUNT(*) FROM questions"),("opts_bad","SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1"),("pickable","SELECT COUNT(*) FROM questions WHERE pickable=1")]:
        print(label,cur.execute(sql).fetchone()[0])
    con.close(); print('已写库',len(do),'题, ts',ts)

if __name__=='__main__': main()
