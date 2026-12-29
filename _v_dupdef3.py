# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import ingest
def mk(seq,stem,ans='',al='',imgs=None):
    return {'seq':seq,'stem':stem,'options':[],'answer':ans,'analysis':al,'images':imgs or [],'qtype':'solve'}
qs=[
 mk(1,'如图，在矩形ABCD中，AB＝4，BC＝3，求对角线AC的长．','5'),
 mk(1,'如图，在矩形ABCD中，AB＝4，BC＝3，求对角线AC的长【IMG:p1_001.png】','','设AC=x'),
 mk(2,'计算下面各题'),
 mk(2,'计算下面各题'),
 mk(3,'求x'),
 mk(3,'求x'),
 mk(4,'第十二题：已知抛物线y＝ax²+bx+c经过点（1，2），求a+b+c的值．（1）求a；（2）求b．'),
 mk(4,'第十二题：已知抛物线y＝ax²+bx+c经过点（1，2），求a+b+c的值．（1）求a；（2）求c．'),
]
kept,dn,filled=ingest._same_rid_dedupe([dict(q) for q in qs])
print('原',len(qs),'保留',len(kept),'丢',dn,'回填',filled)
for q in kept: print('  seq%d ans=%r al=%r imgs=%s stem=%s'%(q['seq'],q['answer'],q['analysis'][:10],q['images'],q['stem'][:40]))
