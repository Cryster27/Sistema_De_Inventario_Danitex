# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['index.py'],
    pathex=[],
    binaries=[],
    datas=[('icono.ico', '.'), ('bienvenida.mp3', '.'), ('welcome.png', '.'), ('Vista_Principal.py', '.'), ('sistema_ventas.py', '.'), ('analisis_ventas.py', '.'), ('gestion_inventario.py', '.')],
    hiddenimports=['mysql.connector', 'pygame', 'PIL', 'PIL.Image', 'PIL.ImageTk', 'customtkinter', 'pdfplumber', 'reportlab', 'matplotlib', 'tkinter', 'threading', 'subprocess'],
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
    name='SistemaInventario',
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
    icon=['icono.ico'],
)
