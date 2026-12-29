# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r'E:\jin\netclass')
os.environ['PARSE_QEDGE']='1'; os.environ['PARSE_SECT']='1'
import ingest
st=ingest.parse_one(735578, force=True)
print('parse_one ->',st)
