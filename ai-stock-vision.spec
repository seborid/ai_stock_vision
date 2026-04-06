# -*- mode: python ; coding: utf-8 -*-
import os
from pathlib import Path

block_cipher = None

# 数据文件
datas = [
    (os.path.join('src', 'ai_stock_vision', 'gui', 'data', 'quick_list.json'),
     os.path.join('ai_stock_vision', 'gui', 'data')),
]

a = Analysis(
    ['entry.py'],
    pathex=['src'],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'ai_stock_vision',
        'ai_stock_vision.gui',
        'ai_stock_vision.gui.stock_viewer',
        'ai_stock_vision.gui.chart_manager',
        'ai_stock_vision.gui.market_chart_manager',
        'ai_stock_vision.gui.styles',
        'ai_stock_vision.gui.constants',
        'ai_stock_vision.api',
        'ai_stock_vision.api.stock_api',
        'ai_stock_vision.api.market_api',
        'ai_stock_vision.api.quick_list',
        'ai_stock_vision.api.openclaw_client',
        'akshare',
        'matplotlib',
        'pandas',
        'numpy',
        'openai',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ai-stock-vision',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
