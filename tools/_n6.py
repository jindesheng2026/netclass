import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()

# 1959155 原卷13：去掉尾部串入的第14题不等式组
s=cur.execute("select stem from questions where id=1959155").fetchone()[0]
s2=s.replace('{x < a-2','').strip()
cur.execute("update questions set stem=? where id=1959155",(s2,))

# 1959156 原卷14：不等式组塌在尾部，重排
stem=('关于 x 的不等式组\n{ x < a − 2\n{ x + 1 > 0\n只有 4 个整数解，则 a 的范围是______．')
cur.execute("update questions set stem=?,opts_bad=0,cond_bad=0,cond_reason=NULL where id=1959156",(stem,))

# 1959157 原卷15：答案根号丢失 + 解析塌
stem15=('如图，在△ABC 中，AB = 4，将△ABC 绕点 B 按逆时针方向旋转 45° 后得到△A′BC′，则阴影部分的面积为______．')
ana15=('由旋转的性质得 △ABC ≌ △A′BC′，所以 S△A′BC′ = S△ABC，\n'
 '从而 S阴影 = S△A′BA + S△A′BC′ − S△ABC = S△A′BA．\n'
 '又 A′B = AB = 4，∠A′BA = 45°，\n'
 '过点 A 作 AD ⊥ A′B 于点 D，则 △ADB 是等腰直角三角形，\n'
 '由勾股定理得 AD² + BD² = AB² = 16，AD = BD，所以 AD = 2√2．\n'
 '故 S阴影 = ½ × A′B × AD = ½ × 4 × 2√2 = 4√2．')
cur.execute("update questions set stem=?,answer='4√2',analysis=?,opts_bad=0,cond_bad=0,cond_reason=NULL where id=1959157",(stem15,ana15))

# 1959159 原卷17：第一条不等式丢失
stem17=('解不等式组\n{ 2(x + 4) ≤ 5(x + 2)\n{ (1 + 3x)/2 > 2x − 1\n并在数轴上表示出它的解集，再求它的整数解．')
ana17=('解不等式① 2(x + 4) ≤ 5(x + 2)：去括号得 2x + 8 ≤ 5x + 10，移项合并得 −3x ≤ 2，即 x ≥ −2/3．\n'
 '解不等式② (1 + 3x)/2 > 2x − 1：去分母得 1 + 3x > 4x − 2，移项合并得 −x > −3，即 x < 3．\n'
 '所以原不等式组的解集为 −2/3 ≤ x < 3，在数轴上从 −2/3 处实心点向右画到 3 处空心点．\n'
 '其中的整数解为 0，1，2．')
cur.execute("update questions set stem=?,analysis=?,opts_bad=0,cond_bad=0,cond_reason=NULL where id=1959159",(stem17,ana17))
c.commit()
for i in (1959155,1959156,1959157,1959159):
    print(i,cur.execute("select length(stem),substr(answer,1,30),pickable,cond_reason from questions where id=?",(i,)).fetchone())
