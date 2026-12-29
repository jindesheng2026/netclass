mods = ['pypdf','docx','win32com.client','fitz']
for m in mods:
    try:
        __import__(m); print(m, 'OK')
    except Exception as e:
        print(m, 'NO', type(e).__name__)
import winreg
try:
    winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, 'Word.Application'); print('Word COM 可用')
except Exception as e:
    print('Word COM 不可用', e)
