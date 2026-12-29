# -*- coding: utf-8 -*-
import sys, csv, db
P={1274057:(25890,'上标降为数字'),1870470:(732591,'吞选项行+吞页脚'),1870471:(732591,'吞页脚(题型标题)'),
1870486:(732591,'吞页脚'),1873341:(732704,'吞页脚'),1874254:(732716,'吞选项行(含补全,保守回滚)'),
1905607:(734955,'吞章节+YABCD合并+AD₃'),1905615:(734955,'吞章节'),1911227:(735971,'上标降为数字'),
1922952:(736596,'吞页脚'),1924794:(736694,'吞页脚+图行'),1924798:(736694,'吞页脚'),1926663:(736768,'吞页脚'),
1926666:(736768,'吞页脚'),1927145:(736781,'吞章节+吞下一题'),1927158:(736781,'吞章节+吞选项行'),
1947910:(737713,'吞页脚'),1963550:(738411,'上标降为数字'),2172222:(731383,'吞页脚')}
with db.db() as c:
    for q in c.execute("select b.qid,b.rid,b.stem from _absorb_bak b where b.rid in (737141,741426)"):
        P.setdefault(q[0],(q[1],'字母灌入汉字/纯噪声'))
    rows=[]
    for qid,(rid,why) in P.items():
        r=c.execute('select stem from _absorb_bak where qid=?',(qid,)).fetchone()
        rows.append([rid,qid,why,(r[0] if r else '')[:300]])
def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
p=r'E:\jin\netclass\data\export\行切块吸附_已回滚清单_20261213.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','qid','回滚原因','已恢复的原题干'])
    for r in sorted(rows): w.writerow([r[0],r[1],r[2],clean(r[3])])
print('已回滚清单', len(rows), '题 ->', p)
