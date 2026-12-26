"""Read live Windows audio endpoints without disturbing PortAudio streams.

PortAudio caches its device inventory across PyAudio instances. A new
instance cannot reliably detect hotplug while another instance is active.
"""

from contextlib import contextmanager
import ctypes as C
from uuid import UUID


_PTR = C.c_void_p
_UINT = C.c_uint32
_CLSID = UUID("bcde0395-e52f-467c-8e3d-c4579291692e").bytes_le
_IID = UUID("a95664d2-9614-4f35-a746-de8db63617e6").bytes_le
# PROPERTYKEY PKEY_Device_FriendlyName (same property as PortAudio WASAPI).
_NAME = UUID("a45c254e-df1c-4efd-8020-67d146a850e0").bytes_le + (14).to_bytes(4, "little")


class _PropVariant(C.Structure):
    _fields_ = [("vt", C.c_uint16), ("reserved", C.c_uint16 * 3),
                ("value", _PTR), ("padding", _PTR)]


def _call(obj, slot, *args):
    """Invoke an MMDevice method whose inputs are UINTs or pointers."""
    table = C.cast(obj, C.POINTER(C.POINTER(_PTR))).contents
    types = [_UINT if isinstance(arg, int) else _PTR for arg in args]
    method = C.WINFUNCTYPE(C.c_int32, _PTR, *types)(table[slot])
    return method(obj, *args)


def _check(hr):
    if hr < 0:
        raise OSError(f"MMDevice failed: 0x{hr & 0xffffffff:08X}")


@contextmanager
def _interface(obj):
    try:
        yield obj
    finally:
        _call(obj, 2)  # IUnknown::Release


def _name(ole, device):
    store = _PTR()
    _check(_call(device, 4, 0, C.byref(store)))  # OpenPropertyStore(STGM_READ)
    with _interface(store):
        prop = _PropVariant()
        try:
            _check(_call(store, 5, _NAME, C.byref(prop)))  # IPropertyStore::GetValue
            if prop.vt != 31 or not prop.value:  # VT_LPWSTR
                raise OSError("MMDevice endpoint name unavailable")
            return C.wstring_at(prop.value)
        finally:
            ole.PropVariantClear(C.byref(prop))


def _devices(ole, enumerator, flow):
    collection = _PTR()
    _check(_call(enumerator, 3, flow, 1, C.byref(collection)))  # DEVICE_STATE_ACTIVE
    names = []
    with _interface(collection):
        count = _UINT()
        _check(_call(collection, 3, C.byref(count)))
        for i in range(count.value):
            device = _PTR()
            _check(_call(collection, 4, i, C.byref(device)))
            with _interface(device):
                names.append(_name(ole, device))
    default = _PTR()
    # Use the same role as PortAudio's WASAPI backend (eMultimedia).
    hr = _call(enumerator, 4, flow, 1, C.byref(default))
    if hr & 0xffffffff == 0x80070490:  # No default endpoint.
        return names, None
    _check(hr)
    with _interface(default):
        return names, _name(ole, default)


def active_endpoints():
    """Return ((output names, default output), (input names, default input))."""
    if not hasattr(C, "WinDLL"):
        raise OSError("MMDevice requires Windows")
    ole = C.WinDLL("ole32.dll", winmode=0x800)
    ole.CoCreateInstance.argtypes = [_PTR, _PTR, _UINT, _PTR, C.POINTER(_PTR)]
    hr = ole.CoInitializeEx(None, 0)
    if hr & 0xffffffff != 0x80010106:  # RPC_E_CHANGED_MODE: caller already uses STA
        _check(hr)
    try:
        enumerator = _PTR()
        _check(ole.CoCreateInstance(_CLSID, None, 1, _IID, C.byref(enumerator)))
        with _interface(enumerator):
            return _devices(ole, enumerator, 0), _devices(ole, enumerator, 1)
    finally:
        if hr >= 0:
            ole.CoUninitialize()
