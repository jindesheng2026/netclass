# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import ingest
def mk(seq,stem,ans='',al='',imgs=None):
    return {'seq':seq,'stem':stem,'options':[],'answer':ans,'analysis':al,'images':imgs or [],'qtype':'solve'}
base='如图，在矩形ABCD中，AB＝4，BC＝3，求对角线AC的长．'
qs=[
 mk(1,base,'5'),                                             # 在原卷（正文版），有答案
 mk(1,base.replace('，', '， '), '', '设AC=x，则 BC=3', ['p1_001.png']),  # 答案版：同文，只有一个空格差
 mk(1,base, '5'),                                            # 第三条完全同文
 mk(2,'计算下面各题'), mk(2,'计算下面各题'),                    # 引导语：不判
 mk(3,'求x'), mk(3,'求x'),                                     # 短题干：不判
]
kept,dn,filled=ingest._same_rid_dedupe([dict(q) for q in qs])
print('原',len(qs),'保留',len(kept),'丢',dn,'回填',filled)
for q in kept: print('  seq%d ans=%r al=%r imgs=%s'%(q['seq'],q['answer'],q['analysis'][:14],q['images']))
