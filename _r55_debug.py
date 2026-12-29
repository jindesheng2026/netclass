# -*- coding: utf-8 -*-
import re
def toks(s): return sorted(re.findall(r'[−\-±≤≥<>]?[0-9A-Za-zπ√]+', s))
for ans in ["2或4/4或2","3或 −1 / −1 或3","-2 或0/0或 -2","(0,-8) 或 (4,0) / (4,0) 或 (0,-8)"]:
    zh=len(re.findall(r'[\u4e00-\u9fff]',ans))
    parts=[x.strip() for x in ans.split("/") if x.strip()]
    ok = "/" in ans and "或" in ans and zh/len(ans)<0.3 and len(parts)==2 and "或" in parts[0] and toks(parts[0])==toks(parts[1])
    print(repr(ans),"zh",zh,"parts",parts,"toks",toks(parts[0]),toks(parts[1]),"->",ok)
