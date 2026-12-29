import importlib
for m in ('pytesseract', 'paddleocr', 'cv2', 'fitz', 'pdfplumber', 'PIL', 'numpy',
          'rapidocr_onnxruntime', 'onnxruntime'):
    try:
        importlib.import_module(m)
        print(m, 'OK')
    except Exception:
        print(m, 'NO')
