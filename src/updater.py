import os
import sys
import ctypes
import hashlib
import tempfile
import subprocess
from pathlib import Path

import requests
from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtWidgets import QProgressDialog

MUTEX_NAME = "annaScriptStudio.Running"

_mutex = None

if sys.platform == "win32":
    from ctypes import wintypes

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
    _kernel32.CreateMutexW.restype = wintypes.HANDLE
    _kernel32.OpenMutexW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    _kernel32.OpenMutexW.restype = wintypes.HANDLE
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _mutex = _kernel32.CreateMutexW(None, False, MUTEX_NAME)


def can_self_update() -> bool:
    return (
        sys.platform == "win32"
        and getattr(sys, "frozen", False)
        and (Path(sys.executable).parent / "unins000.exe").exists()
    )


def other_instances_running() -> bool:
    global _mutex
    _kernel32.CloseHandle(_mutex)
    handle = _kernel32.OpenMutexW(0x00100000, False, MUTEX_NAME)
    if handle:
        _kernel32.CloseHandle(handle)
    _mutex = _kernel32.CreateMutexW(None, False, MUTEX_NAME)
    return bool(handle)


def find_installer(release: dict):
    for asset in release.get("assets", []):
        name = asset["name"].lower()
        if name.endswith(".exe") and "install" in name and asset.get("digest"):
            return asset
    return None


def download_installer(asset: dict, parent):
    progress = QProgressDialog("Downloading update...", "Cancel", 0, asset["size"], parent)
    progress.setWindowTitle("Update")
    progress.setWindowModality(Qt.WindowModality.ApplicationModal)
    progress.setMinimumDuration(0)

    target = Path(tempfile.mkdtemp(prefix="ascript_update_")) / asset["name"]
    digest = hashlib.sha256()
    received = 0

    try:
        with requests.get(asset["browser_download_url"], stream=True, timeout=(3.05, 30)) as response:
            response.raise_for_status()
            with open(target, "wb") as file:
                for chunk in response.iter_content(chunk_size=65536):
                    QCoreApplication.processEvents()
                    if progress.wasCanceled():
                        return None
                    file.write(chunk)
                    digest.update(chunk)
                    received += len(chunk)
                    progress.setValue(min(received, asset["size"]))
    finally:
        progress.close()

    if f"sha256:{digest.hexdigest()}" != asset["digest"]:
        raise ValueError("Checksum mismatch")

    return str(target)


def run_installer(path: str):
    subprocess.Popen(
        [path, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS", "/RELAUNCH=1"],
        env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"},
    )