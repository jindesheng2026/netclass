# -*- coding: utf-8 -*-
P = r'E:\jin\netclass\题库检测规则.MD'
TXT = '''
## D258　答案卷要有卷级身份，不能只靠「题都出池」这种间接状态

**问题**：答案卷（整卷只有答案行、没有题干）此前靠 `parse_status='noanswer'` 和逐题 `pickable=0` 兜着。可 `noanswer` 同时也用于「题目卷但没印答案」（全库 14,208 卷），两者分不开；`pickable` 一旦被重算或被 `force` 重解析，答案行就会重新当题目入池。53640 就是这么一卷：719 条全是「原式=-85」这种答案行，卷内已全出池，但卷本身没有任何身份。

**D258.1 卷级字段 `resources.is_answer_key`**
判据两路取并集：
- A 路：卷内 `ans_paper` 命中率 ≥ 80% 且题数 ≥5（整卷题干缺失、只存答案与解析）
- B 路：v8 纯答案卷判定表（`data\\export\\纯答案卷_识别v8_*.csv`，判定列取「答案卷」）
按此全库识别 81 卷（55 卷 noanswer + 26 卷 parsed —— 后者是当年被误解析成题目卷的答案文件）。这 81 卷 `pickable=1` 的题数为 0，即本来就在池外。

**D258.2 两道解析闸**
- 页面 `/paper/<rid>/parse`：`is_answer_key=1` 直接拒，提示「先清 is_answer_key」
- `ingest.parse_one`：进入即返回，后台批量重解析（含 force）也不会把答案行写回库里
只在这一层拦，就不必依赖 `parse_status` 猜。

**D258.3 页面要给身份**
资料库列表在卷名前显示红标「答案卷 · 仅作答案对照」，避免老师点进去当题目卷布置。

**D258.4 答案卷只做「答案值集合」**
它唯一的用途是给同源题目卷做答案值的弱印证（参 D257.1：序列 ratio < 0.85 时不得逐题挂）。不要把答案卷重解析后当题目卷用。
'''
old = open(P, encoding='utf-8').read()
if 'D258' in old:
    print('已存在 D258')
else:
    open(P, 'a', encoding='utf-8').write(TXT)
    print('已追加 D258，现', len(open(P, encoding='utf-8').read().splitlines()), '行')
