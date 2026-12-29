# -*- coding: utf-8 -*-
import os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
from mathfmt import mathify

STEM="""定义：若两个一元二次方程有且只有一个相同的实数根，我们就称这两个方程互为“同伴方程”．例如 x²=4 和 (x−2)(x+3)=0 有且仅有一个相同的实数根 x=2，所以这两个方程为“同伴方程”．若关于 x 的方程 ax²+bx+c=0(a≠0) 的参数同时满足 4a+2b+c=0 和 4a−2b+c=0，且该方程与 (x+3)(x−n)=0 互为“同伴方程”，则 n= ．"""

ANS="""−2 或 2"""

ANA="""本题考查解一元二次方程，涉及新定义，解题的关键是由 4a−2b+c=0 和 4a+2b+c=0，可得方程 ax²+bx+c=0(a≠0) 的两个实数根为 x₁=−2，x₂=2；由 (x+3)(x−n)=0，可得该方程的根为 x=−3 或 x=n。根据两方程互为“同伴方程”，即得 n=−2 或 n=2．

解：∵同时满足 4a−2b+c=0 和 4a+2b+c=0，
∴方程 ax²+bx+c=0(a≠0) 的两个实数根为 x₁=−2，x₂=2；
∵(x+3)(x−n)=0，
∴x+3=0 或 x−n=0，
∴(x+3)(x−n)=0 的根为 x=−3 或 x=n；
∵ax²+bx+c=0(a≠0) 与 (x+3)(x−n)=0 互为“同伴方程”，
∴n=−2 或 n=2，
故答案为：−2 或 2．"""

for name,t in (("STEM",STEM),("ANS",ANS),("ANA",ANA)):
    h=mathify(t)
    print("="*8,name,"mfrac",h.count("mfrac")," 残行:", "{ a - b" in h)
    print(h)
