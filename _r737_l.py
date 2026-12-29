import sympy as sp
x,y,a,m,n,b=sp.symbols("x y a m n b")
cases={
 "x**2-1":"(x+1)*(x-1)",
 "9*x**2-4*y**2":"(3x+2y)(3x-2y)",
 "(y+1)**2-9":"(y+4)(y-2)",
 "x**2-6*x+9":"(x-3)^2",
 "a**2+49+14*a":"(a+7)^2",
 "a**2-10*a+25":"(a-5)^2",
 "x**2-7*x+12":"(x-3)(x-4)",
 "a**2+2*a-3":"(a-1)(a+3)",
 "x**2+7*x-18":"(x+9)(x-2)",
 "x**2+2*x-8":"(x+4)(x-2)",
 "x**2*y-8*x*y+16*y":"y(x-4)^2",
 "a*b**2+2*a*b+a":"a(b+1)^2",
 "n**2*m-9*m":"m(n+3)(n-3)",
 "12*a**3-3*a":"3a(2a+1)(2a-1)",
}
for k,v in cases.items():
    try: print("%-24s -> %-28s (解析版:%s)" % (k, sp.factor(sp.sympify(k)), v))
    except Exception as e: print(k, "ERR", e)
