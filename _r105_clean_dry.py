# -*- coding: utf-8 -*-
"""通用 clean 桶剥离 dry-run：B04/B04b/B05/B13，按年级。不改库。
用法: python _r105_clean_dry.py --grade 八
"""
import sqlite3, os, csv, re, datetime, argparse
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
SECTION=re.compile(r'^\s*[一二三四五六七八九十百]+\s*[、．.]\s*(解答题|选择题|填空题|计算题|综合题|阅读题|实验题|探究题|创新作业|计算能力每日一练|综合创新作业|基础演练|能力提升|应用题|证明题)[^\n]*$')
SECTION2=re.compile(r'^\s*[一二三四五六七八九十]+\s*[、．.]\s*(选择|填空|计算|解答|判断|作图|操作|应用|阅读|实验|简答|综合|分析|探究)[^\n]*(小题|题|分)[^\n]*$')
SCORE=re.compile(r'^\s*\d+\s*分[。.]?\s*$')
RESIDUAL=re.compile(r'同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*\d|第\s*\d+\s*页|QQ[:：]?\s*\d|(?<![0-9码脚])页(?![码面脚])|日期[:：]|用户[:：]|邮箱[:：]|学号[:：]|王老师|政策、资讯|模拟考试|本大题共|满分\s*\d+\s*分|选择题（本大题|解答题（本大题|解答題')

def clean(text, drop_section):
    out,drops,hold=[],[],[]
    for line in (text or '').split('\n'):
        if drop_section and (SECTION.match(line) or SECTION2.match(line)):
            drops.append(('栏目行',line.strip()[:50])); continue
        nl=line
        for p in TRAIL: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        if RESIDUAL.search(nl):
            hold.append(line.strip()[:60]); out.append(line); continue
        if nl=='': drops.append(('空行','')); continue
        if drop_section and SCORE.match(nl): drops.append(('分值残行',nl)); continue
        if nl!=line: drops.append(('引流片段',line.strip()[:50]))
        out.append(nl)
    res='\n'.join(out); res=re.sub(r'\n{3,}','\n\n',res)
    return res,drops,hold

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--grade',required=True,choices=['七','八','九']); a=ap.parse_args()
    gtag=GT[a.grade]
    det=os.path.join(EXP,f'_r105_{gtag}病害明细_{TODAY}.csv')
    cand={}
    for r in csv.DictReader(open(det,encoding='utf-8-sig')):
        if r['在池']=='是' and r['桶码'] in ('B04_题干水印广告','B04b_解析引流尾行','B05_页脚卷名','B13_题干串下一大题'):
            cand.setdefault(int(r['题目id']),r['桶码'])
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    out=os.path.join(EXP,f'_r105_{gtag}_clean剥离dry_{TODAY}.csv')
    hold_out=os.path.join(EXP,f'_r105_{gtag}_clean转回源_{TODAY}.csv')
    n=0; hold=0; empty=[]; changed=0; unhit=0; per={}
    hold_rows=[]
    with open(out,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['题目id','桶码','字段','删除项','旧文','新文'])
        for qid,b in sorted(cand.items()):
            row=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
            if not row: continue
            drop_sec=b=='B13_题干串下一大题'
            if b in ('B04_题干水印广告','B05_页脚卷名','B13_题干串下一大题'):
                ns,ds,hh=clean(row['stem'] or '',drop_sec); fld='stem'
            else:
                ns,ds,hh=clean(row['analysis'] or '',False); fld='analysis'
            if hh: hold+=1; hold_rows.append((qid,b,fld,' || '.join(hh))); continue
            old=row[fld] or ''
            if ns==old: unhit+=1; continue
            if len(re.sub(r'\s|【IMG:[^】]*】','',ns))<6: empty.append((qid,fld,ns[:40])); continue
            changed+=1; per[b]=per.get(b,0)+1; n+=1
            w.writerow([qid,b,fld,' | '.join(f'{k}:{v}' for k,v in ds),old.replace('\n',' ⏎ '),ns.replace('\n',' ⏎ ')])
    with open(hold_out,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['题目id','桶码','字段','剥离不干净行(转回源)'])
        for x in hold_rows: w.writerow(x)
    print(f'{a.grade} clean 候选 {len(cand)} 可写 {changed} 无变化 {unhit} hold {hold} 删空风险 {len(empty)}')
    print('分桶',per)
    if empty: print('删空风险',empty)
    print(out); print(hold_out)
    con.close()

if __name__=='__main__': main()
