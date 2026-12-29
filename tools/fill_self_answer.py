# -*- coding: utf-8 -*-
"""从「含答案」卷自身的答案段抽取客观题答案，回填到空答案题。
用法: python tools/fill_self_answer.py dry 20 / run
只 UPDATE answer/has_answer，不动 stem。按题号对齐，答案值必须合法。
"""
import csv, json, os, re, sys, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT); os.chdir(ROOT)
import db, textkit

LEGAL=re.compile(r'^[A-DＡ-Ｄ]{1,4}$|^[√×对错]$|^(正确|错误|是|否)$')
ANCHOR=re.compile(r'(参考答案|答\s*案|【答案】|\b答案\b)')
# 形如 1.C 2.B / 1．C； / 1 C / 1、AB
PAIR=re.compile(r'(?<![0-9])(\d{1,3})\s*[.．、:：\)）]?\s*([A-DＡ-Ｄ]{1,4}|√|×|对|错)(?![A-Za-z0-9])')

def find_answers(lines):
    """返回 {seq: 答案}"""
    out={}
    # 从后往前找锚点，答案一般在后段
    starts=[i for i,l in enumerate(lines) if ANCHOR.search(l[:20])]
    zones=[]
    for i in starts:
        seg=lines[i:i+400]
        hits=[m for m in PAIR.finditer(' '.join(seg))]
        # 也逐行匹配（表格型：答案 B A C A）
        if len(hits)>=5:
            zones.append((i,seg))
    if not zones: 
        # 无锚点：全文扫「纯粹的数字+字母序列」行
        seg=lines[-260:]
        if len([m for m in PAIR.finditer(' '.join(seg))])>=5: zones.append((-1,seg))
    if not zones: return {}
    i,seg = max(zones, key=lambda z: len(PAIR.findall(' '.join(z[1]))))
    text=' '.join(seg)
    for m in PAIR.finditer(text):
        k=int(m.group(1)); v=m.group(2)
        v=v.replace('Ａ','A').replace('Ｂ','B').replace('Ｃ','C').replace('Ｄ','D')
        if LEGAL.match(v) and k not in out:
            out[k]=v
    return out

def main(mode='dry', limit=0):
    spec=json.load(open('data/_ans_final_class.json',encoding='utf-8'))
    ids=spec['self']
    if limit: ids=ids[:limit]
    rows=[]; total_q=0; total_got=0; skipped=0
    for rid in ids:
        r=db.q1("select id,name,path from resources where id=?",(rid,))
        if not r: continue
        try: lines,_=textkit.extract_text_lines(r['path'], None, 'sa%d'%rid)
        except Exception as e:
            rows.append({'rid':rid,'name':r['name'][:50],'题':0,'抽到':0,'可用':0,'备注':'抽取失败'}); continue
        if not lines:
            rows.append({'rid':rid,'name':r['name'][:50],'题':0,'抽到':0,'可用':0,'备注':'无文字层'}); skipped+=1; continue
        amap=find_answers(lines)
        qs=db.qall("select id,seq,answer from questions where resource_id=? order by seq",(rid,))
        usable=[(q['id'],amap[q['seq']]) for q in qs if q['seq'] in amap and not (q['answer'] or '').strip()]
        total_q+=len(qs); total_got+=len(usable)
        rows.append({'rid':rid,'name':r['name'][:50],'题':len(qs),'抽到':len(amap),'可用':len(usable),'备注':''})
    with open('data/自带答案_抽取清单.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=['rid','name','题','抽到','可用','备注']); w.writeheader(); w.writerows(rows)
    ok=[x for x in rows if x['可用']>0]
    print("处理 %d 卷：能抽到可用答案 %d 卷，共可回填 %d 题（库内合计 %d 题）" % (len(rows),len(ok),total_got,total_q))
    print("平均每卷可回填 %.1f 题" % (total_got/max(len(ok),1)))
    print("\n命中前 10:")
    for x in sorted(ok,key=lambda y:-y['可用'])[:10]:
        print("  #%-6d %-42s 题%3d 抽到%3d 可用%3d" % (x['rid'],x['name'][:42],x['题'],x['抽到'],x['可用']))
    print("\n抽不到的 %d 卷样本:" % (len(rows)-len(ok)))
    for x in [y for y in rows if y['可用']==0][:8]:
        print("  #%-6d %-42s %s" % (x['rid'],x['name'][:42],x['备注'] or '答案段不可解析'))
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'dry', int(sys.argv[2]) if len(sys.argv)>2 else 0)
