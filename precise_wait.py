"""Interruptible Windows deadlines. No spin loop or global timer resolution change."""
import ctypes as c
import math
import threading
import weakref
from ctypes import wintypes as w

api = c.WinDLL("kernel32", use_last_error=True)
api.CreateEventW.argtypes = (c.c_void_p, w.BOOL, w.BOOL, w.LPCWSTR)
api.CreateEventW.restype = w.HANDLE
api.CreateWaitableTimerExW.argtypes = (c.c_void_p, w.LPCWSTR, w.DWORD, w.DWORD)
api.CreateWaitableTimerExW.restype = w.HANDLE
api.SetWaitableTimer.argtypes = (w.HANDLE, c.POINTER(c.c_longlong), w.LONG, c.c_void_p, c.c_void_p, w.BOOL)
api.SetWaitableTimer.restype = w.BOOL
api.WaitForMultipleObjects.argtypes = (w.DWORD, c.POINTER(w.HANDLE), w.BOOL, w.DWORD)
api.WaitForMultipleObjects.restype = w.DWORD
for fn in (api.SetEvent, api.ResetEvent, api.CloseHandle):
    fn.argtypes = (w.HANDLE,)
    fn.restype = w.BOOL


class InterruptibleTimer:
    def __init__(self):
        self.fallback = threading.Event()
        self.handles = None
        # CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_MODIFY_STATE | SYNCHRONIZE.
        timer = api.CreateWaitableTimerExW(None, None, 2, 0x100002)
        if timer:
            weakref.finalize(self, api.CloseHandle, timer)
            event = api.CreateEventW(None, True, False, None)
            if event:
                weakref.finalize(self, api.CloseHandle, event)
                self.handles = (w.HANDLE * 2)(event, timer)

    def clear(self):
        if self.handles is None:
            self.fallback.clear()
        else:
            api.ResetEvent(self.handles[0])

    def set(self):
        if self.handles is None:
            self.fallback.set()
        else:
            api.SetEvent(self.handles[0])

    def wait(self, timeout):
        if timeout <= 0:
            return
        if self.handles is None:
            self.fallback.wait(timeout)
            return
        due = c.c_longlong(-math.ceil(timeout * 10_000_000))
        if not api.SetWaitableTimer(self.handles[1], c.byref(due), 0, None, None, False):
            raise c.WinError(c.get_last_error())
        # First handle wakes immediately for cancellation and physical input.
        if api.WaitForMultipleObjects(2, self.handles, False, 0xFFFFFFFF) == 0xFFFFFFFF:
            raise c.WinError(c.get_last_error())
