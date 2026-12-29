# -*- coding: utf-8 -*-
"""D38 新族摸底: 多空推理填空, answer 仅摘末值(极短), 完整答案串在解析尾。
只出候选 CSV, 不写库处置。"""
import os, sys, sqlite3, json, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
# 护栏排除
guard=set(x[0] for x in con.execute('select qid from golden_truth'))
guard|=set(x[0] for x in con.execute('select question_id from answers'))
guard|=set(x[0] for x in con.execute('select qid from manual_block'))
rows=con.execute("""select id,resource_id,qtype,stem,answer,analysis,pickable,images
    from questions where pickable=1 and qtype in ('solve','fill')""").fetchall()
out=os.path.join(ROOT,'scratch','D38','D38_multibblank_cand.csv')
n=0; multi=0
with open(out,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['qid','rid','qtype','stem_blanks','ans_len','ans','ana_tail','stem_head'])
    for r in rows:
        qid=r['id']
        if qid in guard or qid in EX: continue
        stem=r['stem'] or ''; ans=(r['answer'] or '').strip(); ana=r['analysis'] or ''
        # 多空: 题干待填空格/下划线 >=2
        blanks=len(re.findall(r'_{2,}|＿+|（\s*）|\(\s*\)',stem))
        if blanks<2: continue
        multi+=1
        al=len(ans)
        # answer 极短(<=12字) 且解析尾含"故答案为/答案为"多值串(含 ; 或 ，， 分隔 >=2 值)
        tail=ana[-120:]
        if al<=12 and ('答案为' in ana[-160:] or '故答案' in ana[-160:]):
            if re.search(r'[；;]',tail) or len(re.findall(r'[，,、]',tail))>=2:
                w.writerow([qid,r['resource_id'],r['qtype'],blanks,al,ans,tail.replace('\n',' ')[:100],stem[:60].replace('\n',' ')])
                n+=1
print('多空题干题(blanks>=2):',multi,' 候选(短答案+解析尾多值串):',n)
print('CSV',out)
con.close()
