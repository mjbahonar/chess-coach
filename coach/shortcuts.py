"""Shortcuts with the Chess Coach icon: next to start.bat, in the Start menu and on the desktop. Windows only."""
import ctypes
import os
import sys
import uuid
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
NAME = "Chess Coach.lnk"
FOLDERS = {"start": 2, "desktop": 16}  # Windows' own numbers: the Programs menu and the desktop


def folder(where):
    buffer = ctypes.create_unicode_buffer(300)
    ctypes.windll.shell32.SHGetFolderPathW(None, FOLDERS[where], None, 0, buffer)
    return Path(buffer.value) if buffer.value else None


def found():
    """{"start": True, "desktop": False}, or {} where there are no such shortcuts."""
    if sys.platform != "win32":
        return {}
    return {w: (f / NAME).exists() for w in FOLDERS if (f := folder(w))}


def switch(where, on):
    if where not in found():
        raise ValueError("Shortcuts work on Windows only.")
    link = folder(where) / NAME
    try:
        if on:
            write(link)
        else:
            link.unlink(missing_ok=True)
    except OSError as exc:
        raise ValueError("Windows did not allow this change.") from exc


def refresh():
    """At every start: the shortcuts there are lead to this folder, also after it was moved or updated."""
    if sys.platform != "win32":
        return
    for link in [APP / NAME] + [folder(w) / NAME for w, there in found().items() if there]:
        try:
            write(link)
        except OSError:  # a read-only folder; the app works without it
            pass


def write(link):
    """Make the shortcut through Windows' IShellLinkW, which also takes paths in Persian."""
    ole, wide = ctypes.oledll.ole32, ctypes.c_wchar_p

    def guid(text):
        return (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID(text).bytes_le)

    def call(thing, number, *args):
        table = ctypes.cast(thing, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        kinds = [type(a) if not isinstance(a, int) else ctypes.c_int for a in args]
        return ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, *kinds)(table[number])(thing, *args)

    started = ctypes.windll.ole32.CoInitialize(None) >= 0
    shell, file = ctypes.c_void_p(), ctypes.c_void_p()
    try:
        ole.CoCreateInstance(guid("00021401-0000-0000-C000-000000000046"), None, 1, guid("000214F9-0000-0000-C000-000000000046"), ctypes.byref(shell))
        # cmd.exe and not start.bat itself: Windows only offers "Pin to taskbar" for programs
        call(shell, 20, wide(os.environ.get("COMSPEC") or r"C:\Windows\System32\cmd.exe"))
        call(shell, 11, wide(r"/c .\start.bat"))
        call(shell, 9, wide(str(APP)))
        call(shell, 7, wide("Chess Coach"))
        call(shell, 17, wide(str(APP / "static" / "logo.ico")), 0)
        call(shell, 15, 7)  # the black window starts minimised
        interface = guid("0000010B-0000-0000-C000-000000000046")
        call(shell, 0, ctypes.cast(interface, ctypes.c_void_p), ctypes.cast(ctypes.byref(file), ctypes.c_void_p))
        call(file, 6, wide(str(link)), 1)
    finally:
        for thing in (file, shell):
            if thing:
                table = ctypes.cast(thing, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
                ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(table[2])(thing)
        if started:
            ctypes.windll.ole32.CoUninitialize()
