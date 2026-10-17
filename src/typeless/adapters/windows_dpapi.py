"""Protección DPAPI con el ámbito del usuario actual de Windows."""

import ctypes
from ctypes import wintypes

from typeless.domain.fragments import StorageError


class _DataBlob(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.POINTER(ctypes.c_ubyte))]


class WindowsDataProtector:
    def __init__(self) -> None:
        self._crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
        self._kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        arguments = (
            ctypes.POINTER(_DataBlob),
            ctypes.c_void_p,
            ctypes.POINTER(_DataBlob),
            ctypes.c_void_p,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.POINTER(_DataBlob),
        )
        for function in (self._crypt32.CryptProtectData, self._crypt32.CryptUnprotectData):
            function.argtypes = arguments
            function.restype = wintypes.BOOL
        self._kernel32.LocalFree.argtypes = (ctypes.c_void_p,)
        self._kernel32.LocalFree.restype = ctypes.c_void_p

    def protect(self, data: bytes) -> bytes:
        return self._transform(data, self._crypt32.CryptProtectData)

    def unprotect(self, data: bytes) -> bytes:
        return self._transform(data, self._crypt32.CryptUnprotectData)

    def _transform(self, data: bytes, function) -> bytes:
        source_buffer = ctypes.create_string_buffer(data)
        source = _DataBlob(len(data), ctypes.cast(source_buffer, ctypes.POINTER(ctypes.c_ubyte)))
        target = _DataBlob()
        try:
            if not function(ctypes.byref(source), None, None, None, None, 0x01, ctypes.byref(target)):
                raise StorageError() from None
            return ctypes.string_at(target.data, target.size)
        finally:
            ctypes.memset(source_buffer, 0, ctypes.sizeof(source_buffer))
            if target.data:
                ctypes.memset(target.data, 0, target.size)
                self._kernel32.LocalFree(target.data)
