# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile
import xml.etree.ElementTree as ET
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
NS={'m':'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def q(tag): return tag.split('}')[-1]
def omath_text(om, depth=0):
    out=[]
    for child in om:
        t=q(child.tag)
        if t=='sSup':
            e=child.find('m:e',NS); sup=child.find('m:sup',NS)
            base=omath_text(e,depth+1) if e is not None else ''
            exp=omath_text(sup,depth+1) if sup is not None else ''
            out.append('%s^(%s)'%(base,exp))
        elif t=='sSub':
            e=child.find('m:e',NS); sub=child.find('m:sub',NS)
            base=omath_text(e,depth+1) if e is not None else ''
            s=omath_text(sub,depth+1) if sub is not None else ''
            out.append('%s_%s'%(base,s))
        elif t=='r':
            out.append(''.join(x.text or '' for x in child.findall('m:t',NS)))
        else:
            out.append(omath_text(child,depth+1))
    return ''.join(out)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for rid in [16433,16302,735427,735467,735459,735408]:
    r=db.execute("SELECT path,name FROM resources WHERE id=?",(rid,)).fetchone()
    z=zipfile.ZipFile(r['path']); root=ET.fromstring(z.read('word/document.xml'))
    print('='*60,'rid',rid)
    for om in root.iter('{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath'):
        txt=omath_text(om)
        if '^' in txt and ('x' in txt):
            print('  ',txt)
db.close()
