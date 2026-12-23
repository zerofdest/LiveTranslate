"""Windows GPU enumeration, without third-party Python or inference dependencies."""
import ctypes as C
from dataclasses import dataclass
from uuid import UUID

NVIDIA_VENDOR = 0x10DE
_MIB = 1024 * 1024
_DXGI_ERROR_NOT_FOUND = 0x887A0002


@dataclass(frozen=True)
class Adapter:
    name: str
    vendor_id: int
    device_id: int
    dedicated_bytes: int

    @property
    def vram_mib(self):
        return self.dedicated_bytes // _MIB


class _Luid(C.Structure):
    _fields_ = [("low", C.c_uint32), ("high", C.c_int32)]


class _AdapterDesc(C.Structure):
    _fields_ = [
        ("description", C.c_wchar * 128),
        ("vendor_id", C.c_uint32), ("device_id", C.c_uint32),
        ("subsys_id", C.c_uint32), ("revision", C.c_uint32),
        ("dedicated_video_memory", C.c_size_t),
        ("dedicated_system_memory", C.c_size_t),
        ("shared_system_memory", C.c_size_t),
        ("luid", _Luid), ("flags", C.c_uint32),
    ]


def _com_method(obj, index, result, *args):
    table = C.cast(obj, C.POINTER(C.POINTER(C.c_void_p))).contents
    return C.WINFUNCTYPE(result, C.c_void_p, *args)(table[index])


def _release(obj):
    _com_method(obj, 2, C.c_uint32)(obj)


def enumerate_adapters():
    """Enumerate hardware via DXGI 1.1. DedicatedVideoMemory is SIZE_T."""
    # Windows x64 is the target of the downloaded runtime packages.
    if not hasattr(C, "WinDLL") or C.sizeof(C.c_void_p) != 8:
        raise OSError("DXGI x64 requires 64-bit Windows")
    dll = C.WinDLL("dxgi.dll", winmode=0x800)  # LOAD_LIBRARY_SEARCH_SYSTEM32
    create = dll.CreateDXGIFactory1
    create.argtypes = [C.c_void_p, C.POINTER(C.c_void_p)]
    create.restype = C.c_int32
    iid = (C.c_ubyte * 16).from_buffer_copy(
        UUID("770aae78-f26f-4dba-a829-253c83d1b387").bytes_le)
    factory = C.c_void_p()
    hr = create(iid, C.byref(factory))
    if hr < 0:
        raise OSError(f"CreateDXGIFactory1 failed: 0x{hr & 0xffffffff:08X}")
    adapters = []
    try:
        enumerate_one = _com_method(factory, 12, C.c_int32, C.c_uint32, C.POINTER(C.c_void_p))
        index = 0
        while True:
            adapter = C.c_void_p()
            hr = enumerate_one(factory, index, C.byref(adapter))
            if hr & 0xffffffff == _DXGI_ERROR_NOT_FOUND:
                break
            if hr < 0:
                raise OSError(f"EnumAdapters1 failed: 0x{hr & 0xffffffff:08X}")
            index += 1
            try:
                desc = _AdapterDesc()
                get_desc = _com_method(adapter, 10, C.c_int32, C.POINTER(_AdapterDesc))
                hr = get_desc(adapter, C.byref(desc))
                if hr < 0:
                    raise OSError(f"GetDesc1 failed: 0x{hr & 0xffffffff:08X}")
                if not desc.flags & 2:  # DXGI_ADAPTER_FLAG_SOFTWARE
                    adapters.append(Adapter(desc.description, desc.vendor_id, desc.device_id,
                                            desc.dedicated_video_memory))
            finally:
                _release(adapter)
    finally:
        _release(factory)
    return adapters


class _VkInstanceCreateInfo(C.Structure):
    _fields_ = [
        ("s_type", C.c_uint32), ("p_next", C.c_void_p), ("flags", C.c_uint32),
        ("application_info", C.c_void_p), ("layer_count", C.c_uint32),
        ("layers", C.c_void_p), ("extension_count", C.c_uint32),
        ("extensions", C.c_void_p),
    ]


class _VkQueueFamily(C.Structure):
    _fields_ = [("flags", C.c_uint32), ("count", C.c_uint32),
                ("timestamp_bits", C.c_uint32), ("granularity", C.c_uint32 * 3)]


def _vk_fn(dll, name, result, *args):
    fn = getattr(dll, name)
    fn.restype = result
    fn.argtypes = args
    return fn


def vulkan_discrete_devices():
    """Return PCI IDs of Vulkan-visible discrete GPUs with a compute queue.

    Only the immutable properties prefix is read. A generously sized aligned
    buffer accommodates the complete fixed Vulkan 1.0 properties structure.
    No logical device or inference context is created.
    """
    if not hasattr(C, "WinDLL") or C.sizeof(C.c_void_p) != 8:
        raise OSError("Vulkan probing requires 64-bit Windows")
    dll = C.WinDLL("vulkan-1.dll", winmode=0x800)
    ptr = C.c_void_p
    u32p = C.POINTER(C.c_uint32)
    create = _vk_fn(dll, "vkCreateInstance", C.c_int32, C.POINTER(_VkInstanceCreateInfo), ptr, C.POINTER(ptr))
    destroy = _vk_fn(dll, "vkDestroyInstance", None, ptr, ptr)
    enumerate_devices = _vk_fn(dll, "vkEnumeratePhysicalDevices", C.c_int32, ptr, u32p, C.POINTER(ptr))
    properties = _vk_fn(dll, "vkGetPhysicalDeviceProperties", None, ptr, ptr)
    queue_families = _vk_fn(dll, "vkGetPhysicalDeviceQueueFamilyProperties", None, ptr, u32p, C.POINTER(_VkQueueFamily))
    info = _VkInstanceCreateInfo(s_type=1)  # VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO
    instance = ptr()
    result = create(C.byref(info), None, C.byref(instance))
    if result != 0:
        raise OSError(f"vkCreateInstance failed: {result}")
    try:
        count = C.c_uint32()
        result = enumerate_devices(instance, C.byref(count), None)
        if result != 0:
            raise OSError(f"vkEnumeratePhysicalDevices failed: {result}")
        if not count.value:
            return set()
        devices = (ptr * count.value)()
        result = enumerate_devices(instance, C.byref(count), devices)
        if result != 0:
            raise OSError(f"vkEnumeratePhysicalDevices failed: {result}")
        eligible = set()
        for device in devices[:count.value]:
            # VkPhysicalDeviceProperties starts with 5 uint32 fields:
            # apiVersion, driverVersion, vendorID, deviceID, deviceType.
            buffer = (C.c_uint64 * 512)()
            properties(device, C.byref(buffer))
            fields = C.cast(buffer, u32p)
            if fields[4] != 2:  # VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU
                continue
            families_count = C.c_uint32()
            queue_families(device, C.byref(families_count), None)
            if not families_count.value:
                continue
            families = (_VkQueueFamily * families_count.value)()
            queue_families(device, C.byref(families_count), families)
            if any(f.count and f.flags & 2 for f in families[:families_count.value]):
                eligible.add((fields[2], fields[3]))
        return eligible
    finally:
        destroy(instance, None)
