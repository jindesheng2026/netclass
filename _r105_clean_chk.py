# -*- coding: utf-8 -*-
"""复核 clean dry：可写题新文残留扫描 + hold 清单核对。"""
import sqlite3, os, csv, re, datetime, argparse, importlib.util
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
GT={'七':'G7','八':'G8','九':'G9'}
# 复用 dry 的 clean/正则
spec=importlib.util.spec_from_file_location('cdry',os.path.join(ROOT,'_r105_clean_dry.py'))
# 不执行 main，手动取函数：直接复制关键正则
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
    out=[]
    for line in (text or '').split('\n'):
        if drop_section and (SECTION.match(line) or SECTION2.match(line)): continue
        nl=line
        for p in TRAIL: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        if RESIDUAL.search(nl): out.append(line); continue
        if nl=='': continue
        if drop_section and SCORE.match(nl): continue
        out.append(nl)
    return '\n'.join(out)

for grade in ('八','九'):
    g=GT[grade]; det=os.path.join(EXP,f'_r105_{g}病害明细_{TODAY}.csv')
    cand={}
    for r in csv.DictReader(open(det,encoding='utf-8-sig')):
        if r['在池']=='是' and r['桶码'] in ('B04_题干水印广告','B04b_解析引流尾行','B05_页脚卷名'):
            cand.setdefault(int(r['题目id']),r['桶码'])
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    resid=[]; empty=[]
    for qid,b in cand.items():
        row=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        if not row: continue
        ds=b=='B13_题干串下一大题'
        fld='analysis' if b=='B04b_解析引流尾行' else 'stem'
        ns=clean(row[fld] or '',ds); old=row[fld] or ''
        if ns==old: continue
        if RESIDUAL.search(ns): resid.append((qid,b,re.sub(r'\s+',' ',ns)[:90]))
        if len(re.sub(r'\s|【IMG:[^】]*】','',ns))<6: empty.append(qid)
    print(f'{grade} 可写候选外残留 {len(resid)} 删空 {len(empty)}')
    for x in resid: print('  ',x)
    con.close()
