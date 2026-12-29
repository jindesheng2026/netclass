# -*- coding: utf-8 -*-
import sys, os, json
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import textkit, parser
path, media, tag, outp = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
lines, _ = textkit.extract_text_lines(path, media, tag)
textkit.convert_wmf_to_png(media)
qs = parser.try_multi_set(lines) or parser.parse_lines(lines)
json.dump(qs or [], open(outp, 'w', encoding='utf-8'), ensure_ascii=False)
