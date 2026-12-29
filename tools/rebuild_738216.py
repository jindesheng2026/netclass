# -*- coding: utf-8 -*-
r"""rebuild_738216.py —— 738216 整卷重建（B 级放行验证样板）

原卷 6 页题干已逐页渲染核对。缺陷：卷首「测试范围」被当成第 1 题、√3 丢根号、
下标错位成 A B C + 1 1 1、页脚「页」混入、Ð 乱码、第 25 题漏第 (3) 问。
"""
import json, sqlite3

DB = r'E:\jin\netclass\data\app.db'
RID = 738216

# qid -> (stem, options, answer, analysis, images)
FIX = {
# 第 2 题：题干尾部「 a b」是 B 选项的分式碎片；选项 B 塌成「>」，D 尾部多「2 2」
1959144: (
 '如果 a > b，下列不等式中不正确的是（　）',
 ['a − 3 > b − 3', 'a/2 > b/2', '−2a < −2b', '1 − 2a > 1 − 2b'],
 'D',
 '不等式基本性质：两边同加(减)同一个数，不等号方向不变；两边同乘(除以)同一个正数，方向不变；'
 '同乘(除以)同一个负数，方向改变。\n'
 'A：两边同时减 3，得 a − 3 > b − 3，正确；\n'
 'B：两边同时除以 2，得 a/2 > b/2，正确；\n'
 'C：两边同时乘 −2，得 −2a < −2b，正确；\n'
 'D：由 C 知 −2a < −2b，两边同时加 1 得 1 − 2a < 1 − 2b，故 D 错误。\n'
 '题目问「不正确的是」，故选 D。', []),

# 第 5 题：选项 D 尾部混入页脚「页」
1959147: (
 '如图，在五边形 ABCDE 中，∠A + ∠B + ∠E = 300°，DP、CP 分别平分∠EDC、∠BCD，则∠P 的度数是（　）',
 ['60°', '55°', '50°', '45°'],
 'A',
 '五边形内角和 = (5 − 2) × 180° = 540°。\n'
 '由 ∠A + ∠B + ∠E = 300°，得 ∠EDC + ∠BCD = 540° − 300° = 240°。\n'
 'DP、CP 分别平分 ∠EDC、∠BCD，故 ∠PDC + ∠PCD = ½ × 240° = 120°。\n'
 '在 △CDP 中，∠P = 180° − 120° = 60°。故选 A。',
 ['p738216_p1_1.png']),

# 第 6 题：AC = 4√3 丢根号，选项 4√3、2√5 同样丢
1959148: (
 '如图，△ABC 中，∠ABC = 120°，AB = BC，将△ABC 沿射线 BC 方向平移得对应△DEF，'
 '过点 B 作 BO ⊥ AC，垂足为 O，BO 交 DE 于点 P．若 AC = 4√3，CE = 3BE，则 PD 的长是（　）',
 ['4', '4√3', '3', '2√5'],
 'C',
 '∵ ∠ABC = 120°，AB = BC，∴ ∠A = ∠ACB = 30°。\n'
 '∵ BO ⊥ AC，∴ AO = CO = ½AC = 2√3（等腰三角形三线合一）。\n'
 '在 Rt△BOC 中，∠OCB = 30°，设 BO = x，则 BC = 2x，由 BC² = BO² + CO² 得 4x² = x² + 12，'
 'x = 2，故 BO = 2，BC = 4。\n'
 '由 CE = 3BE 且 BE + CE = BC = 4，得 BE = 1，CE = 3。\n'
 '平移得 DE ∥ AB、EF ∥ BC，∠DEF = ∠ABC = 120°；又 ∠OBC = 120° − 60° = 60°，'
 '故 ∠EBP = 60°，∠BEP = 60°，△BEP 为等边三角形，PE = BE = 1。\n'
 'PD = DE − PE = AB − PE = BC − PE = 4 − 1 = 3。故选 C。',
 ['p738216_p2_4.png']),

# 第 11 题：尾部混入「页」
1959153: (
 '若某个直角三角形的一个锐角是 63°，则它的另一个锐角的度数为______．',
 [], '27°',
 '直角三角形两锐角互余：90° − 63° = 27°。', []),

# 第 18 题：尾部混入「页」
1959160: (
 '如图，在 Rt△ABC 中，∠ACB = 90°，∠A = 42°，△ABC 的外角∠CBD 的平分线 BE 交 AC 的延长线于点 E．\n'
 '(1)求∠CBE 的度数；\n'
 '(2)过点 D 作 DF ∥ BE，交 AC 的延长线于点 F，求∠F 的度数．',
 [], '(1)∠CBE = 66°；(2)∠F = 24°',
 '(1)∵ ∠ACB = 90°，∠A = 42°，∴ ∠ABC = 48°，∴ 外角∠CBD = 180° − 48° = 132°。\n'
 '∵ BE 平分∠CBD，∴ ∠CBE = ½ × 132° = 66°。\n'
 '(2)∵ ∠ACB = 90°，∠CBE = 66°，∴ 在 △BCE 中 ∠CEB = 180° − 90° − 66° = 24°。\n'
 '∵ DF ∥ BE，∴ ∠F = ∠CEB = 24°。',
 ['p738216_p3_1.png']),

# 第 20 题：ÐB 乱码
1959162: (
 '如图，在四边形 ABCD 中，∠B = 90°，E 是 CD 的中点，连接 AE、AC，且 AC = AD，AB = AE．\n'
 '(1)求证：CA 平分∠BCE；\n'
 '(2)若 AD ∥ BC，CD = 2，求四边形 ABCD 的周长．',
 [], '(1)见解析；(2)5 + √3',
 '(1)∵ AC = AD，E 是 CD 的中点，∴ AE ⊥ CD，∠AEC = 90°。\n'
 '在 Rt△ABC 和 Rt△AEC 中，AB = AE，AC = AC，∴ Rt△ABC ≌ Rt△AEC（HL），\n'
 '∴ ∠BAC = ∠EAC，即 CA 平分∠BCE。\n'
 '(2)∵ AC = AD，AE ⊥ CD，∴ ∠EAC = ∠EAD。\n'
 '又由 (1) ∠BAC = ∠EAC，∴ ∠BAC = ∠EAC = ∠EAD。\n'
 '∵ AD ∥ BC，∠B = 90°，∴ ∠BAD = 90°，∴ ∠BAC = 30°。\n'
 '在 Rt△ABC 中，∠B = 90°，∠BAC = 30°，∴ BC = ½AC。\n'
 '∵ CD = 2，E 为中点，∴ CE = 1，在 Rt△AEC 中 ∠EAC = 30°，AC = 2CE = 2，∴ BC = 1，AB = √3。\n'
 '又 AC = AD = 2，AD ∥ BC，故四边形 ABCD 周长 = AB + BC + CD + DA = √3 + 1 + 2 + 2 = 5 + √3。',
 ['p738216_p4_2.png']),

# 第 21 题：下标全塌（△ABC + 1 1 1），答案「³.5」是 3.5
1959163: (
 '如图，在平面直角坐标系中，已知点 A(−2,2)，B(−1,4)，C(−4,5)，请解答下列问题：\n'
 '(1)△ABC 的面积为______；\n'
 '(2)将△ABC 绕点 O 按顺时针方向旋转 90° 得到△A₁B₁C₁，作出△A₁B₁C₁，并写出 C₁ 坐标；\n'
 '(3)作出△ABC 关于 (1,0) 成中心对称的△A₂B₂C₂，并写出 A₂ 坐标．',
 [], '(1)3.5；(2)见解析，C₁(5,4)；(3)见解析，A₂(4,−2)',
 '(1)用割补法：△ABC 的外接矩形为 3×3，减去三个直角三角形，\n'
 'S = 9 − ½×1×2 − ½×1×3 − ½×2×3 = 9 − 1 − 1.5 − 3 = 3.5。\n'
 '(2)绕原点顺时针旋转 90°：(x, y) → (y, −x)。C(−4,5) → C₁(5,4)。\n'
 '(3)关于 (1,0) 中心对称：(x, y) → (2 − x, −y)。A(−2,2) → A₂(4,−2)。',
 ['p738216_p4_1.png']),

# 第 25 题：PB = √3 丢根号、漏第 (3) 问、答案 √7 / 4√10 丢根号
1959167: (
 '如图 1，在等边三角形 ABC 内有一点 P，且 PA = 2，PB = √3，PC = 1，将△BPC 绕点 B 逆时针旋转 60°，'
 '画出旋转后的图形（如图 2），连接 PP′，可得△P′PB 是等边三角形，而△PP′A 又是直角三角形'
 '（由勾股定理的逆定理可证），\n'
 '(1)则∠BPC = ______°；\n'
 '(2)求出等边△ABC 的边长；\n'
 '(3)通过类比探究，参考小明同学的思路，解决问题：如图 3，在正方形 ABCD 外有一点 P，'
 '且 PA = 4，PB = √2，PC = 2√5，求∠APB 的度数和正方形 ABCD 的周长．',
 [], '(1)150；(2)√7；(3)45°，4√10',
 '(1)由旋转得 BP′ = BP = √3，P′A = PC = 1，∠P′BA = ∠PBC，∠AP′B = ∠BPC。\n'
 '∵ ∠P′BA + ∠ABP = ∠PBC + ∠ABP = ∠ABC = 60°，且 BP = BP′，\n'
 '∴ △BPP′ 是等边三角形，PP′ = √3，∠BP′P = 60°。\n'
 '在 △AP′P 中，P′A² + PP′² = 1 + 3 = 4 = PA²，∴ ∠AP′P = 90°。\n'
 '∴ ∠BPC = ∠AP′B = 90° + 60° = 150°。\n'
 '(2)过 B 作 BM ⊥ AP′，交 AP′ 的延长线于 M。\n'
 '∠BP′P = 60°，∠AP′P = 90°，∴ ∠MP′B = 180° − 90° − 60° = 30°。\n'
 'BM = BP′·sin30° = √3/2，P′M = BP′·cos30° = 3/2。\n'
 'AM = AP′ + P′M = 1 + 3/2 = 5/2。\n'
 'AB² = AM² + BM² = 25/4 + 3/4 = 7，∴ 边长 AB = √7。\n'
 '(3)将△BPC 绕点 B 逆时针旋转 90° 得△BP′A（C 落到 A），则 BP′ = BP = √2，P′A = PC = 2√5，'
 '∠PBP′ = 90°，故 △BPP′ 为等腰直角三角形，PP′ = 2，∠BP′P = 45°。\n'
 '在 △AP′P 中，PP′² + PA² = 4 + 16 = 20 = P′A²，∴ ∠APP′ = 90°。\n'
 '∴ ∠APB = ∠APP′ − ∠BPP′ = 90° − 45° = 45°。\n'
 '在 △ABP 中由余弦定理：AB² = PA² + PB² − 2·PA·PB·cos45° = 16 + 2 − 2×4×√2×(√2/2) = 18 − 8 = 10，\n'
 '∴ 正方形边长 AB = √10，周长 = 4√10。',
 ['p738216_p6_1.png']),
}


def main():
    c = sqlite3.connect(DB)
    # 1) 删卷首说明
    n = c.execute("delete from questions where id=1959142").rowcount
    print('删除卷首说明 #1959142：%d 行' % n)
    # 2) 逐题写回
    for qid, (stem, opts, ans, ana, imgs) in FIX.items():
        c.execute("""update questions set stem=?, options=?, answer=?, analysis=?, images=?,
                     opts_bad=0, cond_bad=0, cond_reason=NULL, pickable=1 where id=?""",
                  (stem, json.dumps(opts, ensure_ascii=False), ans, ana,
                   json.dumps(imgs, ensure_ascii=False), qid))
    print('已修 %d 题' % len(FIX))
    # 3) 题号重排 1..N（先挪到负区避免唯一冲突）
    rows = c.execute("select id from questions where resource_id=? order by seq", (RID,)).fetchall()
    c.execute("update questions set seq=-seq where resource_id=?", (RID,))
    for i, (qid,) in enumerate(rows, 1):
        c.execute("update questions set seq=? where id=?", (i, qid))
    c.execute("update resources set question_count=? where id=?", (len(rows), RID))
    print('题号重排 %d 题' % len(rows))
    c.commit()
    print('\n核对：')
    for r in c.execute("select id,seq,pickable,length(stem) from questions where resource_id=? order by seq", (RID,)):
        pass
    rows = c.execute("select id,seq,pickable,length(stem),substr(stem,1,34) from questions where resource_id=? order by seq", (RID,)).fetchall()
    for r in rows:
        print('  #%-8d seq%-2d pk%s len%-4d %s' % r)
    c.close()


if __name__ == '__main__':
    main()
