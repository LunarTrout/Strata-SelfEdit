"""Smoke-test the optional GPU projection primitive on an idle NVIDIA device."""
import ctypes as C
from pathlib import Path
import math
import re

CUDA = C.WinDLL("nvcuda.dll")
PU = C.c_uint64
P = C.c_void_p
I = C.c_int
U = C.c_uint
S = C.c_size_t


def call(name, types, *args):
    fn = getattr(CUDA, name)
    fn.argtypes = types
    fn.restype = I
    rc = fn(*args)
    if rc:
        raise RuntimeError(f"{name}: CUDA driver error {rc}")


ptx = Path(__file__).with_name("rank_one.sm70.ptx").read_bytes()
symbol = re.search(rb"\.visible \.entry\s+(\w+)\(", ptx).group(1)
device = I()
context = P()
module = P()
kernel = P()
call("cuInit", [U], 0)
call("cuDeviceGet", [C.POINTER(I), I], C.byref(device), 0)
call("cuCtxCreate_v2", [C.POINTER(P), U, I], C.byref(context), 0, device)
try:
    call("cuModuleLoadData", [C.POINTER(P), P], C.byref(module),
         C.cast(C.c_char_p(ptx), P))
    call("cuModuleGetFunction", [C.POINTER(P), P, C.c_char_p], C.byref(kernel), module, symbol)
    gpu_y, gpu_u = PU(), PU()
    y = (C.c_float * 8)(3, 4, 9, -99, 2, -1, 7, -99)
    u = (C.c_float * 3)(0.6, 0.8, 0)
    call("cuMemAlloc_v2", [C.POINTER(PU), S], C.byref(gpu_y), C.sizeof(y))
    call("cuMemAlloc_v2", [C.POINTER(PU), S], C.byref(gpu_u), C.sizeof(u))
    call("cuMemcpyHtoD_v2", [PU, P, S], gpu_y, C.byref(y), C.sizeof(y))
    call("cuMemcpyHtoD_v2", [PU, P, S], gpu_u, C.byref(u), C.sizeof(u))
    width, stride, alpha = I(3), I(4), C.c_float(0.5)
    params = (P * 5)(*[C.cast(C.byref(item), P) for item in (gpu_y, gpu_u, width, stride, alpha)])
    call("cuLaunchKernel", [P, U, U, U, U, U, U, U, P, P, P],
         kernel, 2, 1, 1, 256, 1, 1, 0, None, params, None)
    call("cuCtxSynchronize", [])
    call("cuMemcpyDtoH_v2", [P, PU, S], C.byref(y), gpu_y, C.sizeof(y))
    expected = [1.5, 2, 9, -99, 1.88, -1.16, 7, -99]
    assert all(math.isclose(a, b, abs_tol=1e-6) for a, b in zip(y, expected)), list(y)
    print("V100 CUDA rank-one: two strided rows, signed components and untouched padding PASS")
finally:
    call("cuCtxDestroy_v2", [P], context)

