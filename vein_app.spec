# -*- mode: python ; coding: utf-8 -*-

# VEIN Mod Loader - Complete Standalone Build Specification
# This spec file bundles ALL dependencies so the .exe works on any Windows PC

import os

block_cipher = None

# Comprehensive analysis with all dependencies
a = Analysis(
    ['vein_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('img', 'img'),  # Bundle all images
    ],
    hiddenimports=[
        # Core Python modules
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'tkinter.simpledialog',
        
        # Our modules
        'vein_core',
        'vein_config', 
        'vein_theme',
        
        # Windows API
        'win32api',
        'win32con', 
        'win32gui',
        'win32process',
        'pywintypes',
        'winreg',
        
        # Standard library modules
        'os',
        'sys',
        'subprocess',
        'datetime',
        'time',
        'shutil',
        'webbrowser',
        'json',
        're',
        'typing',
        
        # Additional modules that might be needed
        'collections',
        'functools',
        'itertools',
        'platform',
        'threading',
        'urllib',
        'urllib.parse',
        'pathlib',
        
        # Encoding modules
        'encodings',
        'encodings.utf_8',
        'encodings.cp1252',
        'encodings.mbcs',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude heavy unused libraries
        'matplotlib',
        'numpy',
        'scipy',
        'pandas',
        'PyQt5',
        'PyQt6',
        'PySide2',
        'PySide6',
        'IPython',
        'jupyter',
        'notebook',
        'sphinx',
        'pytest',
        'pip',
        'setuptools',
        'wheel',
        'distutils',
        '_pytest',
        'PIL',
        'cv2',
        'tensorflow',
        'torch',
        'sklearn',
        'requests',
        'urllib3',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Bundle everything into the executable
pyz = PYZ(
    a.pure, 
    a.zipped_data,
    cipher=block_cipher,
)

# Create standalone executable with all dependencies
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Vein_Mod_Loader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='img\\vein.ico',
    version='version_info.py',
)




