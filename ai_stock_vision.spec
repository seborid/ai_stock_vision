# -*- mode: python ; coding: utf-8 -*-
import sys
from PyInstaller.utils.hooks import (
    collect_all,
    copy_metadata,
)

block_cipher = None

# 收集包含数据文件/原生库的包
datas = []
binaries = []
hiddenimports = [
    'matplotlib.backends.backend_tkagg',
    'tkinter.ttk',
    'pandas._libs',
    'httpx',
    'h11',
    'httpcore',
    'anyio',
    'sniffio',
]

for pkg in ['akshare', 'py_mini_racer', 'matplotlib', 'curl_cffi', 'lxml']:
    pkg_datas, pkg_bins, pkg_hiddenimports = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_bins
    hiddenimports += pkg_hiddenimports

# importlib.metadata 数据
for meta_pkg in ['openai', 'httpx']:
    datas += copy_metadata(meta_pkg)

# 排除无用后端（节省 ~15MB）
excludes = [
    'PyQt5', 'PyQt6', 'PySide2', 'PySide6',
    'gtk', 'PyGTK', 'wx', 'wxpython',
    'matplotlib.backends.backend_qt5agg',
    'matplotlib.backends.backend_qt5cairo',
    'matplotlib.backends.backend_gtk3agg',
    'matplotlib.backends.backend_gtk3cairo',
    'matplotlib.backends.backend_wxagg',
    'matplotlib.backends.backend_wxcairo',
]

a = Analysis(
    ['src/ai_stock_vision/__main__.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='AI Stock Vision',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='AI Stock Vision',
)

app = BUNDLE(
    coll,
    name='AI Stock Vision.app',
    icon=None,
    bundle_identifier='com.aistockvision.app',
    info_plist={
        'CFBundleShortVersionString': '1.1.0',
        'CFBundleName': 'AI Stock Vision',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '10.15',
    },
)
