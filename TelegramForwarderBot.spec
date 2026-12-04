# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = []
binaries = []
hiddenimports = []
tmp_ret = collect_all('telethon')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

EXCLUDES = [
    'PIL', 'Pillow', 'numpy', 'scipy', 'pandas', 'torch', 'torchvision', 'torchaudio',
    'tensorflow', 'keras', 'sklearn', 'scikit-learn', 'skimage', 'cv2', 'opencv-python',
    'PySide6', 'PySide2', 'PyQt5', 'PyQt6', 'shiboken6', 'tkinter', '_tkinter',
    'matplotlib', 'plotly', '_plotly_utils', 'seaborn', 'bokeh',
    'nltk', 'spacy', 'transformers', 'diffusers', 'accelerate', 'datasets',
    'onnx', 'onnxruntime', 'faiss', 'faiss_cpu', 'ml_dtypes', 'pyarrow',
    'yt_dlp', 'av', 'moviepy', 'imageio', 'mutagen', 'hachoir',
    'IPython', 'ipykernel', 'jupyter', 'notebook', 'traitlets', 'jedi', 'parso',
    'pytest', 'unittest', 'pydoc', 'doctest', 'sphinx',
    'fastapi', 'starlette', 'uvicorn', 'httpx', 'httpcore', 'anyio', 'aiohttp',
    'requests', 'urllib3', 'curl_cffi', 'websockets', 'playwright', 'selenium',
    'fitz', 'pymupdf', 'pypdfium2', 'pdfplumber', 'pdfminer', 'docx', 'openpyxl', 'lxml',
    'cryptography', 'Cryptodome', 'pywin32', 'win32com', 'pythoncom', 'pywintypes',
    'setuptools', 'pkg_resources', 'distutils', 'pip', 'wheel',
]

a = Analysis(
    ['telegram_bot.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='TelegramForwarderBot',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
