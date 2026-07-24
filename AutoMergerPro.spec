# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src\\main_app.py'],
    pathex=['.'],
    binaries=[],
    datas=[('config', 'config'), ('data', 'data'), ('src', 'src')],
    hiddenimports=['tkinter', 'nltk', 'nltk.data'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='AutoMergerPro',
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
