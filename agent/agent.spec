# -*- mode: python ; coding: utf-8 -*-
"""
终端安全监控Agent PyInstaller配置文件
用于将Python Agent打包为Windows可执行程序
"""
import sys
from PyInstaller.utils.hooks import collect_data_files

block_cipher = None

# 收集数据文件
datas = [
    ('config', 'config'),  # 包含配置文件
]

# 隐藏导入（可能缺失的模块）
hiddenimports = [
    'psutil',
    'requests',
    'scapy',
    'scapy.all',
    'scapy.packet',
    'scapy.fields',
    'scapy.utils',
    'sqlite3',
    'json',
    'socket',
    'threading',
    'logging',
]

a = Analysis(
    ['agent.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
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
    name='TerminalSecurityAgent',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # 显示控制台窗口，方便调试
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 可以添加自定义图标
)
