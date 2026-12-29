# -*- coding: utf-8 -*-
import re, importlib.util, os
ROOT=r'E:\jin\netclass'
spec=importlib.util.spec_from_file_location('ca',os.path.join(ROOT,'_r105_clean_all.py'))
ca=importlib.util.module_from_spec(spec); spec.loader.exec_module(ca)
t='（2023 春·山东淄博·六年级统考期中）若5² × 5𝑚 = 5²2，9𝑛 ÷ 3𝑛 = 3，则𝑚 + 𝑛 = ． 页 初中同步资料请加微信93943383'
TRAIL_EXTRA=[re.compile(r'页\s*初中同步资料请加微信\s*\d*'),re.compile(r'初中同步资料请加微信\s*\d*')]
nl=t
for p in ca.TRAIL: nl=p.sub(' ',nl)
for p in TRAIL_EXTRA: nl=p.sub(' ',nl)
nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
print('剥后:[%s]'%nl)
for m in ca.RESIDUAL.finditer(nl): print('RESIDUAL命中:',m.group(0),m.start())
