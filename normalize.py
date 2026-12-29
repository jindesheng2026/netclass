"""文本可比性口径：题目、卷名、答案的归一化。

两档强度，一个 module（见 docs/adr/0001-三个归一化入口.md）：

  stem_key(text)        题干全文身份：剥标记 + 去空白。保留标点与数字，用于相等判断
  match_key(text)       题干模糊匹配：stem_key 再去标点。用于锚点、选项比对
  fingerprint(text)     题干指纹：match_key 的前 FINGERPRINT_LEN 字，用于跨卷配对
  paper_name_key(name)  卷名 key：去修饰词与结尾数字
  answer_text(s)        判分文本：全半角折叠，保留标点

为什么身份档不能去标点：全库 1,145,220 题里，去标点会让 98.6% 的题干 key 变化，
其中「3.5 / 35」「1/2 / 12」这类数值题会被判成同一道。dedupe 的 md5 指纹
（2026-12-06 D165 定）必须保持 stem_key 这一档。

兑换码（redeem.code_key）与图片缓存（imgocr.cache_key）不属于此模块：
它们是码与文件，不是文本。
"""

import os
import re
import unicodedata

#: 题干里的图片占位符，IMG 与 FIG 两种都算（FIG 见 5,087 道题的题图回填）
MARKER = re.compile(r"【(?:IMG|FIG):[^】]*】")

SPACE = re.compile(r"[\s\u3000\u00a0]+")

PUNCT = re.compile(
    r"[，。、；：？！“”‘’（）()【】\[\]《》…—·,.;:?!\"'`~/\\+=*^%$#@<>"
    r"＝＋－×÷∠△⊥∥°①②③④⑤⑥⑦⑧⑨⑩\-]"
)

#: 题干指纹的配对长度。改动会改变历史配对结果，见 ADR-0001。
FINGERPRINT_LEN = 14

#: 卷名里要整体去掉的括注
_NAME_NOISE = re.compile(r"（[^）]*）|\([^)]*\)|【[^】]*】")

#: 卷名的修饰词，长词在前，避免「含答案」先被「答案」吃掉
_NAME_WORDS = re.compile(
    r"(含答案解析版|含答案解析|答案与解析|答案及解析|答案解析|参考答案|解析版|"
    r"教师版|学生版|原卷版|精校版|含答案|原卷|详解|答案|解析)"
)

_TRAIL_DIGITS = re.compile(r"[0-9]+$")
_NAME_SEP = re.compile(r"[_\-—\s]+")


def stem_key(text):
    """题干身份档：剥图片标记、去空白。标点与数字保留。"""
    if not text:
        return ""
    return SPACE.sub("", MARKER.sub("", str(text)))


def match_key(text):
    """题干模糊档：stem_key 再去标点。用于锚点对齐与选项比对。"""
    return PUNCT.sub("", stem_key(text))


def fingerprint(text):
    """题干指纹：match_key 的前 FINGERPRINT_LEN 字。"""
    return match_key(text)[:FINGERPRINT_LEN]


def paper_name_key(name):
    """卷名 key：文件名去括注、去「教师版/解析版/含答案」等修饰、去结尾数字。"""
    s = os.path.splitext(str(name or ""))[0]
    s = _NAME_NOISE.sub("", s)
    s = _NAME_WORDS.sub("", s)
    s = _NAME_SEP.sub("", s)
    return _TRAIL_DIGITS.sub("", s)


def answer_text(s):
    """判分文本：NFKC 折叠全半角，空白压掉，中文标点归到 ASCII。"""
    if s is None:
        return ""
    s = unicodedata.normalize("NFKC", str(s))
    s = s.replace("\u00a0", " ").replace("\u3000", " ")
    s = s.strip().lower()
    s = re.sub(r"\s+", "", s)
    return s.replace("，", ",").replace("；", ";").replace("。", ".")