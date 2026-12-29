# -*- coding: utf-8 -*-
import importlib.util as iu
for m in ('fitz','pdfminer','PyPDF2','pypdf'):
    print(m, bool(iu.find_spec(m)))
