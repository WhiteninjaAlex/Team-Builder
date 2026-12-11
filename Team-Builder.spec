# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path


project_directory = Path(SPECPATH).resolve()
data_files = [
    (str(project_directory / "hero_data.json"), "."),
    (str(project_directory / "relationship_weights.json"), "."),
]

a = Analysis(
    [str(project_directory / "team-builder.py")],
    pathex=[str(project_directory)],
    binaries=[],
    datas=data_files,
    hiddenimports=[],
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
    name="TeamBuilder",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
