# -*- coding: utf-8 -*-
"""题目配图分级：网页和 Word 导出共用一套判定，避免两边大小不一致"""

import os

_CACHE = {}

# 机构广告水印 md5 黑名单（D502 三轮全库摘除后前置，入库/渲染/导出遇同类直接隐藏）
# 1 logo 横条"曹老师数学/教思考 传方法 提分快" 634×197
# 2 文字条"曹老师数学" 360×112（无二维码）
# 3 二维码+老师头像 298×299
# 4 二维码缩小版 170×171
# 5 D508W 跃哥数学：横幅"跃哥数学"(585×125/332×71~72) + 中心嵌人像二维码(142~266 近方)，共 28 个母版 md5
_WM_MD5 = {
    '8e985e79c7753a8ffdf80f39cf97cf1b',
    '7b119aac30ac5a11f161591f88e8d2de',
    '02da81f67b3e9ab2e44a02892b1053b2',
    '0167be1e5cebe66268accfa0a55fa54c',
    # 跃哥数学横幅
    'de5db3ed62cb33b7128e707577eed800',
    '66fc256bf952a81bf1a569ee21ed29c2',
    '5393e7060833cea7044026bf02ee9387',
    '092485f03ed7e28d22c7b8f95e7f426f',
    'cd38dda4f485ad16591c8827074dd418',
    '8f2cc2c36d9f5998ffd6c4e28b305da0',
    # 跃哥数学人像二维码
    'b6697d4792558b137f93ef6805b0c51b',
    '3a1f52730f78b6f8bb2ae4231db8f783',
    '307411788a3c506c5293dce9150cdfce',
    '0f32beae0c142fbba64e94c5ef45863b',
    '6c6cff8307f385f5c61becf54df47cd5',
    '2d1d0b08768c7f8dca9a2516f07516af',
    '6da2a31413c641e4ee225876ee305dce',
    '9bf073d63615a7bb5fd454bf5a70f221',
    '93bf35e27f3658449a60aa7398957c6c',
    'e88424242c6794ef1da730d4ad29570b',
    'e5403985ffbb0376649de1adeeecd315',
    'c32db9023780ef7e239ba4414f0ff8e6',
    'ba4a39eb8cfbc81cc17fa45f20cc0fa2',
    '4a263dc4c99c38dbc86d5ce30989d067',
    '8164845125bd76f507723651e739390a',
    'aa2124999caf223364c7792af3bbb947',
    'c819b86067fe0b27a2524d04db01efb1',
    'be991e6701dc75645ed1a2c83f70dae8',
    '99b579dfb78e1f3d5521512a9b23283d',
    '310e9a990d318d43b403ab0a0faba6f9',
    'd99a47dbcd9cfd58f93f8f81d761afa5',
    'd03d942a4603e9ee0f3e4b481ff25727',
    # D548（#1288418）学科网/组卷网尾图广告族：
    # 1 "免费增值服务介绍" 双二维码 1240×1484（590 份切图、603 题引用）
    '76c4656b8c7ba162ff6e64edb5e1b2c9',
    # 2 人像二维码大/小两个版式（渲染侧一并隐藏，防止同类卷尾广告漏出）
    'afaaa67792a83fafb402049c95e408c0',
    '71db5c8385b2a26d60d384f412340e6a',
    # 3 学科网"反盗版维权声明"整页告示
    '375afab25193e7bfe50a55473ab2a29a',
    # D666（#1268671）跃哥数学横幅/浅色斜水印的三种补充版式
    '4c9f123da3e51fbdac14e68ca91c9449',
    'f9d2d21ab1302f569680e022a2499896',
    'a88da8d7602410738e14d0643b02f781',
}
_WM_CACHE = {}


def _wm_hit(path):
    if path in _WM_CACHE:
        return _WM_CACHE[path]
    ok = False
    try:
        import hashlib
        with open(path, 'rb') as f:
            ok = hashlib.md5(f.read()).hexdigest() in _WM_MD5
    except OSError:
        ok = False
    _WM_CACHE[path] = ok
    return ok


def kind(path, office=None):
    """eq=行内公式/符号，fig=插图，wide=横排组图，sm=小符号，hide=水印条/黑块
    office：原始标记是 .wmf/.emf（Word 公式/绘图对象）时按行内文字处理"""
    if office is None:
        root = os.path.splitext(path or '')[0]
        office = os.path.exists(root + '.wmf') or os.path.exists(root + '.emf')
    # 文件不存在或 0 字节（PDF 抽图时图框坐标越界会落出空文件）：页面别出破图
    try:
        if not path or os.path.getsize(path) == 0:
            return 'hide'
    except OSError:
        return 'hide'
    # md5 黑名单优先：机构水印图片在任何尺寸/比例判据之前直接隐藏
    if _wm_hit(path):
        return 'hide'
    key = (path or '', bool(office))
    if key in _CACHE:
        return _CACHE[key]
    k = 'eq' if office else _kind(path)
    _CACHE[key] = k
    return k


def _flat(im, mode='L'):
    """把图压成白底再转灰度/RGB。

    PIL 的 convert('L') 直接丢 alpha：透明像素的 RGB 是 (0,0,0)，转完就是纯黑。
    透明底配图于是整张变成黑块，走过 `dark/total > 0.85 且 light < 0.03` 那条判 hide
    的分支，题干里直接消失（#1282703 的数轴图 504×147、92.8% 像素透明 → 判 100% 黑）。
    """
    from PIL import Image
    if im.mode in ('RGBA', 'LA', 'P', 'PA'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    return im.convert(mode)


def _kind(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            w, h = im.size
            if not h:
                return 'hide'
            # 1 亿像素级的大图（扫描件整页照）解码要几十秒，且不可能是水印条/黑块，
            # 直接按插图处理，别为判 hide 去 resize 它（全库扫描时会被拖死）
            if w * h > 40000000:
                return 'fig'
            ratio = float(w) / float(h)
            if ratio > 6.0:
                # 300dpi 下的一行公式本身就是细长条（3584×576≈6.2:1）。原来「宽≥1200 就
                # 当版权水印隐藏」，把选项/题干里的公式整条吞掉（#1086561 的 C 选项直接消失）。
                # 现在只按内容判：彩色高亮底、灰底/黑条、空白条才算水印，白底黑字照常显示。
                rgb = _flat(im, 'RGB').resize((120, max(1, int(h * 120 / float(w)))))
                cp = rgb.tobytes()
                col = sum(1 for i in range(0, len(cp), 3)
                          if max(cp[i:i + 3]) - min(cp[i:i + 3]) > 40)
                if col > 0.05 * (len(cp) // 3):
                    return 'hide'   # 带高亮底色的版权水印
                if w >= 1200:
                    gr = _flat(im).resize((160, max(1, int(h * 160 / float(w)))))
                    px = gr.tobytes()
                    dk = sum(1 for v in px if v < 160) / float(len(px))
                    if dk >= 0.5 or dk <= 0.004:
                        return 'hide'   # 灰底/黑条，或空无一字的空白条
                    return 'eq'         # 白底黑字的细长公式，照常上屏
            if os.path.splitext(path)[1].lower() in ('.wmf', '.emf'):
                return 'eq'
            im = _flat(im)
            gw = 160
            g = im.resize((gw, max(1, int(h * gw / float(w)))))
            px = g.tobytes()
            total = float(len(px))
            dark = sum(1 for v in px if v < 160)
            if dark / total > 0.85:
                # 全黑块才隐藏。深底白字的极小公式碎图（分式分子被 PDF 填黑，只有一两个
                # 白字，如 #760 的「1」）整块是黑的，但有一小片白，隐藏会让题干缺数字
                light = sum(1 for v in px if v > 200) / total
                if light < 0.03:
                    return 'hide'
                if w * h <= 6000:
                    return 'sm'
            hits = [i for i, v in enumerate(px) if v < 160]
            if not hits:
                # 纯白才算空白。浅灰/浅蓝线条的方格纸、浅色示意图灰度落在 200-240，
                # 原来一律隐藏，作图题就只剩一句「在方格纸上设计你喜欢的图形」（#1376）
                near = sum(1 for v in px if v < 240) / total
                if w * h >= 12000 and near >= 0.02:
                    return 'fig'
                return 'hide'
            xs = [i % gw for i in hits]
            ys = [i // gw for i in hits]
            bw = max(xs) - min(xs) + 1
            bh = max(ys) - min(ys) + 1
            fill = bw * bh / total
            gh = len(px) // gw
            cols = [any(px[y * gw + x] < 160 for y in range(gh)) for x in range(gw)]
            hole = sum(1 for x in range(min(xs), max(xs) + 1) if not cols[x]) / float(bw)
    except Exception:
        return 'eq'
    if w * h >= 12000 and 0.5 <= ratio <= 2.2 and fill >= 0.8:
        return 'fig'            # 几何图、装置图、照片、表格图
    # 高度够、宽度够的方形块，基本都是几何图/实物图（公式很少有这么"高"的）
    if w >= 120 and h >= 90 and w * h >= 12000 and 0.6 <= ratio <= 3.2:
        return 'fig'
    if w >= 500 and ratio >= 2.0 and (hole >= 0.18 or (w >= 800 and ratio >= 2.6)):
        return 'wide'           # 一排几个小图
    if w * h <= 6000:
        return 'sm'
    return 'eq'
