# -*- coding: utf-8 -*-
import sys, csv, random
sys.path.insert(0,r'E:\jin\netclass')
import db
RIDS=[int(r['rid']) for r in csv.DictReader(open(r'E:\jin\netclass\data\export\回切收益_暴涨卷_20261213.csv',encoding='utf-8-sig'))]
ph=','.join('?'*len(RIDS))
JD={
2256923:'题面公式乱码(y=k2+1)，答案C无法核',
2257368:'对',2256924:'对(图选项)',2258005:'部分：第(2)问答案缺',
2257689:'对',2258428:'对',2257640:'对',2256139:'对',
2255603:'对(题面含乱码)',2257231:'对',2256327:'对',
2257129:'解析错配(属别的题)',2256123:'对',2255772:'对',
2255588:'答案尾部带junk(知识点行)',2255845:'解析错配(属别的题)',
2256099:'对',2259292:'题面分数丢失，答案C无法核',
2258974:'对',2259512:'多小问只给一个答案',
740915:'对',740898:'对',737862:'答案疑错：直角三角形条件个数应为C给D',
738253:'对',734447:'对',
732216:'对(选项D带junk)',740784:'对',731251:'对',731733:'对'}
with db.db() as c:
    rows=c.execute('select id,resource_id,seq,qtype,stem,answer,options from questions where resource_id in (%s) and pickable=1 and has_answer=1'%ph,RIDS).fetchall()
random.seed(20261213); s20=random.sample(rows,20)
ch=[r for r in rows if r[3]=='choice']
random.seed(7); s10=random.sample(ch,10)
def clip(s,n):
    s=(s or '').replace('\n',' ')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
p=r'E:\jin\netclass\data\export\回切_答案错配抽检_30条_20261213.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['组','qid','rid','seq','qtype','题干','选项','答案','人工判定'])
    for r in s20:
        w.writerow(['解答/填空20',r[0],r[1],r[2],r[3],clip(r[4],120),clip(r[6],80),clip(r[5],60),JD.get(r[0],'未判')])
    for r in s10:
        w.writerow(['选择题10',r[0],r[1],r[2],r[3],clip(r[4],120),clip(r[6],80),clip(r[5],60),JD.get(r[0],'未判')])
print('ok',p)
