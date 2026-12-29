# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0,r'E:\jin\netclass')
import db
NEG=u'﹣－−–\\-'
def fix(s):
    if not s: return s
    # 相邻成对的 x1 与 x²/x2 由运算符连接
    s=re.sub(u'(?<![0-9A-Za-z])x1([' + NEG + u'+])x²', u'x₁\\1x₂', s)
    s=re.sub(u'(?<![0-9A-Za-z])x²([' + NEG + u'+])x1', u'x₂\\1x₁', s)
    # x1 / x2 后紧跟分隔符或等号 -> 下标
    s=re.sub(u'(?<![0-9A-Za-z])x1(?=[＝=，,；;\\s])', u'x₁', s)
    s=re.sub(u'(?<![0-9A-Za-z])x2(?=[＝=，,；;\\s])', u'x₂', s)
    # x² 视为 x₂：前面不是字母数字、后面是等号且等号后是数值/根号/图
    s=re.sub(u'(?<![0-9A-Za-z])x²(?=[＝=])(?=[＝=][' + NEG + u']?[0-9√【])', u'x₂', s)
    return s

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,options from questions where pickable=1
        and (options like '%x1＝%' or options like '%x1=%' or options like '%x1﹣%' or options like '%x1-%')""").fetchall()
    n=0; changed=0; samples=[]; chg=[]
    for qid,op in rows:
        try: arr=json.loads(op) if op else []
        except Exception: continue
        if not isinstance(arr,list): continue
        new=[fix(x) if isinstance(x,str) else x for x in arr]
        n+=1
        if new!=arr:
            changed+=1; chg.append(qid)
            if len(samples)<14: samples.append((qid,arr,new))
    print('可解析',n,'将变化',changed)
    for qid,a,b in samples:
        print('==',qid)
        for x,y in zip(a,b):
            if x!=y: print('   -',x); print('   +',y)
    # 未变化的
    print('--- 未变化 ---')
