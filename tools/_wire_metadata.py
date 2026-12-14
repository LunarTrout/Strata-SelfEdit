import pathlib

src = pathlib.Path("strata-test-src/engine/src/kernels/cuda/projection_diagnostic.cu")
text = src.read_text(encoding="utf-8")

# Allocate device metadata and the error flag wherever the rank buffer is allocated, and free them with it.
old_alloc = """            check(cudaMalloc(&adapter.device_rank, sizeof(int)));"""
new_alloc = """            check(cudaMalloc(&adapter.device_rank, sizeof(int)));
            check(cudaMalloc(&adapter.device_meta, sizeof(selfedit_v2::Meta)));
            check(cudaMalloc(&adapter.error_flag, sizeof(int)));
            check(cudaMemset(adapter.error_flag, 0, sizeof(int)));"""
assert old_alloc in text
text = text.replace(old_alloc, new_alloc, 1)

old_free = """    if (adapter.device_rank) cudaFree(adapter.device_rank);"""
new_free = """    if (adapter.device_rank) cudaFree(adapter.device_rank);
    if (adapter.device_meta) cudaFree(adapter.device_meta);
    if (adapter.error_flag) cudaFree(adapter.error_flag);"""
assert old_free in text
text = text.replace(old_free, new_free, 1)

# Publish metadata at the safe boundary of every reload path that sets rank/mode/norm.
old_meta = """        adapter.gate_mode = factors.gate_mode;
        adapter.preserve_norm = factors.preserve_norm;"""
new_meta = """        adapter.gate_mode = factors.gate_mode;
        adapter.preserve_norm = factors.preserve_norm;
        selfedit_v2::Meta meta{static_cast<int>(rank), factors.gate_mode, factors.preserve_norm ? 1 : 0};
        check(cudaMemcpy(adapter.device_meta, &meta, sizeof(meta), cudaMemcpyHostToDevice));
        check(cudaMemset(adapter.error_flag, 0, sizeof(int)));"""
if old_meta in text:
    text = text.replace(old_meta, new_meta, 1)
    print("metadata published on the multi-reload path")
else:
    print("WARN: multi-reload metadata anchor not found; needs manual placement")

src.write_text(text, encoding="utf-8")