# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

added_files = [
    ('config', 'config'),
    ('data', 'data'),
]

a = Analysis(
    ['src/main_app.py'],
    pathex=['src'],
    binaries=[],
    datas=added_files,
    hiddenimports=['tkinter', 'nltk', 'nltk.data'],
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
    name='AutoMergerPro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='scripts/automerger.ico',  # Optional: Add this if you have an icon
)