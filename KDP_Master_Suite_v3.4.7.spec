# -*- mode: python ; coding: utf-8 -*-
import sys
import os
from pathlib import Path
from PyInstaller.utils.hooks import collect_all

def detect_tcl_tk_paths():
    """Detect Tcl/Tk library paths at build time"""
    # Strategy 1: Check for build_config.json overrides
    config_path = Path('.') / 'build_config.json'
    tcl_override = None
    tk_override = None
    if config_path.exists():
        try:
            import json
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                tcl_config = config.get('tcl', {})
                tcl_override = tcl_config.get('library')
                tk_override = tcl_config.get('tk_library')
        except Exception:
            pass
    
    # If overrides are specified and valid, use them
    if tcl_override and tk_override:
        tcl_path = Path(tcl_override)
        tk_path = Path(tk_override)
        if tcl_path.exists() and tk_path.exists():
            return (str(tcl_path), str(tk_path))
    
    # Strategy 2: Common installation locations
    system = sys.platform
    if system == "win32":
        # Windows: check common Python installation paths
        base_paths = [
            Path(sys.prefix) / 'tcl',
            Path(sys.base_prefix) / 'tcl',
            Path("C:/Program Files/Python{}/tcl".format(sys.version_info.major)),
            Path("C:/Program Files/Python{}{}/tcl".format(sys.version_info.major, sys.version_info.minor)),
        ]
        # For each base path, look for tcl and tk directories
        for base in base_paths:
            if base.exists():
                # Look for version-specific directories first
                tcl_candidates = list(base.glob(f'tcl{sys.version_info.major}.*'))
                tk_candidates = list(base.glob(f'tk{sys.version_info.major}.*'))
                if tcl_candidates and tk_candidates:
                    # Take the first match (should be most specific)
                    return (str(tcl_candidates[0]), str(tk_candidates[0]))
                # Fallback to any tcl/tk directories
                tcl_dirs = list(base.glob('tcl*'))
                tk_dirs = list(base.glob('tk*'))
                if tcl_dirs and tk_dirs:
                    return (str(tcl_dirs[0]), str(tk_dirs[0]))
    elif system == "darwin":  # macOS
        # Common macOS locations
        base_paths = [
            Path("/Library/Frameworks/Python.framework/Versions") / f"{sys.version_info.major}.{sys.version_info.minor}" / 'tcl',
            Path("/opt/homebrew/Frameworks/Python.framework/Versions") / f"{sys.version_info.major}.{sys.version_info.minor}" / 'tcl',
            Path("/usr/local/Frameworks/Python.framework/Versions") / f"{sys.version_info.major}.{sys.version_info.minor}" / 'tcl',
        ]
        for base in base_paths:
            if base.exists():
                tcl_candidate = base / 'tcl'
                tk_candidate = base / 'tk'
                if tcl_candidate.exists() and tk_candidate.exists():
                    return (str(tcl_candidate), str(tk_candidate))
    else:  # Linux and others
        # Common Linux locations
        base_paths = [
            Path("/usr/lib/tcl"),
            Path("/usr/local/lib/tcl"),
            Path(sys.prefix) / 'lib' / f'tcl{sys.version_info.major}.{sys.version_info.minor}',
            Path(sys.base_prefix) / 'lib' / f'tcl{sys.version_info.major}.{sys.version_info.minor}',
        ]
        for base in base_paths:
            if base.exists():
                tcl_candidate = base / f'tcl{sys.version_info.major}.{sys.version_info.minor}'
                tk_candidate = base / f'tk{sys.version_info.major}.{sys.version_info.minor}'
                if tcl_candidate.exists() and tk_candidate.exists():
                    return (str(tcl_candidate), str(tk_candidate))
                tcl_dirs = list(base.glob('tcl*'))
                tk_dirs = list(base.glob('tk*'))
                if tcl_dirs and tk_dirs:
                    return (str(tcl_dirs[0]), str(tk_dirs[0]))
    
    # Strategy 3: Fallback to hardcoded common locations (for backward compatibility)
    # These are the original hardcoded paths from the spec file
    hardcoded_tcl = r'C:\Program Files\Python314\tcl\tcl8.6'
    hardcoded_tk = r'C:\Program Files\Python314\tcl\tk8.6'
    if Path(hardcoded_tcl).exists() and Path(hardcoded_tk).exists():
        return (hardcoded_tcl, hardcoded_tk)
    
    # If nothing found, return None (will cause error later, but better than wrong paths)
    return (None, None)

# Detect Tcl/Tk paths
tcl_path, tk_path = detect_tcl_tk_paths()

# Prepare datas array
datas = [('.env.template', '.'), ('data', 'data'), ('knowledge', 'knowledge'), ('themes', 'themes'), ('docs', 'docs'), ('app', 'app'), ('modules', 'modules')]

# Add Tcl/Tk data if paths were found
if tcl_path and tk_path:
    datas.append((tcl_path, '_tcl_data'))
    datas.append((tk_path, '_tk_data'))
    print(f"Using Tcl/Tk paths: Tcl={tcl_path}, Tk={tk_path}")
else:
    print("WARNING: Tcl/Tk paths not found - build may fail")
    # Still add the hardcoded paths as fallback (will likely fail if not present)
    datas.append((r'C:\Program Files\Python314\tcl\tcl8.6', '_tcl_data'))
    datas.append((r'C:\Program Files\Python314\tcl\tk8.6', '_tk_data'))

binaries = [('C:\\Users\\Alan\\AppData\\Local\\Programs\\Python\\Python311\\python311.dll', '.')]
hiddenimports = ['google.genai', 'pycparser.lextab', 'pycparser.yacctab', '_tkinter', 'tkinter', 'pystray._win32', 'PIL._tkinter_finder', 'requests', 'sv_ttk', 'markdown2', 'weasyprint', 'winotify', 'pydantic', 'psutil', 'secrets', 'app.core.doc_updater', 'app.core.env_manager', 'sqlite3', 'cryptography', 'tkinter.filedialog', 'tkinter.messagebox', 'tkinter.scrolledtext', 'logging.handlers', 'json', 'csv', 'zipfile', 'shutil', 'subprocess', 'threading', 'urllib.request', 'urllib.error', 'pathlib', 'datetime', 're', 'atexit', 'time', 'socket', 'webbrowser', 'http.server', 'hashlib', 'base64', 'json', 'urllib.parse', 'customtkinter', 'app.ui.tabs.settings_tab', 'app.modules.processing.integrate_knowledge', 'app.core.ollama_pool', 'modules.manual_analyzer']
tmp_ret = collect_all('tkinter')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('sv_ttk')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('pydantic')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('psutil')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('cryptography')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('customtkinter')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['gui_app.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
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
    [],
    exclude_binaries=True,
    name='KDP_Master_Suite_v3.4.7',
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
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='KDP_Master_Suite_v3.4.7',
)
