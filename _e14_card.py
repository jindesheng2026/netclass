# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
W = 1560
M = 60


def F(sz, b=False):
    return ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc" if b else r"C:\Windows\Fonts\msyh.ttc", sz)


f_h, f_s, f_b = F(46, True), F(30, True), F(27)

blocks = []


def b(t, c=(51, 65, 85)):
    blocks.append(("b", t, c))


def s(t, c=(120, 53, 15)):
    blocks.append(("s", t, c))


def gap(n=10):
    blocks.append(("g", "", n))


b("29 卷人工看 = 318 处答案差异。第一版判据把两类真答案判成垃圾，差点清空。")
gap(8)
s("一、被误判的两类真答案", (153, 27, 27))
b("· 解答题长答案：171 字的「(1)科普类图书单价 20 元…」被「过长>120」命中")
b("· 公式图答案：【IMG:p25042_258.png】 本身就是这道题的答案形态，被判「图占位」")
gap(6)
s("二、口径改成按题型分流（已写进 §D408）", (30, 64, 175))
b("choice -> 值不是 A-D 才算垃圾          judge -> 值不是 对/错/√/× 才算垃圾")
b("fill -> 空、>80 字、写成选项字母 A-D    solve -> 空、只是选项字母、只是图占位、抄题干、含解析套话")
b("「过长」不再单独作为垃圾判据 —— 解答题答案本来就长。")
gap(6)
s("三、能自动落库的只有两类，其余一律不动", (6, 95, 70))
b("1) 替换：库值是硬垃圾，且沙盒值是正常形态（choice 要 A-D；fill/solve 不能是单个字母、不能只有图）")
b("2) 清空：库值是抄题干 / 含解析套话 / 选择题非选项 / 判断题非对错 / 填空过长")
b("3) 不动：沙盒坏→保留库；图占位对图占位；「都像答案但不同」")
gap(6)
s("四、本次落库与校验", (22, 78, 99))
b("落库 9 条 / 4 卷：739474 #8/#11/#26、739585 #7、25042 #12/#25/#26、17990 #30/#38")
b("每卷建 _d408_<rid>_bak；台账 data\\export\\答案人工看处置台账_20261215_0941.json")
b("golden.py snapshot 重建 34,855 卷基线 -> check：10 真值通过、0 卷变化")
gap(6)
s("五、剩 184 处是「答案错位」，不是引擎坏", (88, 28, 135))
b("PDF 双栏答案区按列顺序读出，题号与答案错位；库与沙盒各吃到不同错位段，两边都不一定对。")
b("自动判不出谁对 —— 已导出 data\\export\\答案错位待核清单_20261215.csv（25 卷）")
b("高频：26255(23) 739475(18) 26269(15) 732766(14) 16397(13) 25042(13) 739474(8) 18264(8)")
gap(10)
s("教训：判据口径本身会制造新错误 —— 批量清答案前，先分题型、先 dry-run、先看前 10 条真值形态", (153, 27, 27))

# 高度估算
hh = 86 + 26 + M
for kind, t, c in blocks:
    if kind == "g":
        hh += int(c) + 18
    elif kind == "s":
        hh += 54
    else:
        tw = f_b.getlength(t)
        avail = W - 2 * M - 16
        lines = max(1, int(tw / avail) + 1)
        hh += lines * 42 + 6
H = int(hh)

img = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 86], fill=(23, 37, 84))
d.text((M, 18), "答案差异不能一把尺子量到底 · D408", font=f_h, fill=(255, 255, 255))
y = 86 + 26
for kind, t, c in blocks:
    if kind == "g":
        y += int(c) + 18
        continue
    if kind == "s":
        d.text((M, y), t, font=f_s, fill=c)
        y += 54
        continue
    avail = W - 2 * M - 16
    line = ""
    for ch in t:
        if f_b.getlength(line + ch) > avail:
            d.text((M + 8, y), line, font=f_b, fill=c)
            y += 42
            line = ch
        else:
            line += ch
    if line:
        d.text((M + 8, y), line, font=f_b, fill=c)
        y += 42
    y += 6

out = r"data\export\答案差异判据_D408_20261215.png"
img.save(out)
print(out, img.size, "内容底边", y)
