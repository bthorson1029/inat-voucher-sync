# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for a standalone Windows build of Voucher Sync.

Build locally:
    pip install -r requirements.txt pyinstaller
    pyinstaller --noconfirm inat_voucher_sync.spec

Produces a single windowed executable at dist/VoucherSync.exe with the OCR
engine (RapidOCR + its ONNX models and the onnxruntime native libraries) and
the ZBar barcode reader bundled — so end users need no Python, no pip, and no
Tesseract.
"""
from PyInstaller.utils.hooks import collect_all

datas, binaries, hiddenimports = [], [], []

# Bundle, for each package, its data files + native binaries + submodules so
# the app works offline with no install step. collect_all is needed because the
# app imports these lazily (e.g. `from rapidocr_onnxruntime import RapidOCR`,
# `from pyzbar.pyzbar import decode`), which on its own wouldn't drag in the
# ONNX model files or ZBar's native library (libzbar-64.dll + libiconv).
for pkg in ("rapidocr_onnxruntime", "onnxruntime", "pyzbar"):
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden

a = Analysis(
    ["inat_voucher_sync.py"],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="VoucherSync",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,                 # GUI app — no console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
