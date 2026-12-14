import pathlib

src = pathlib.Path("strata-test-src/engine/src/kernels/cuda/projection_diagnostic.cu")
text = src.read_text(encoding="utf-8")
ref = pathlib.Path("engine-fixes/factored_v2_reference.cuh").read_text(encoding="utf-8")

# Take only the namespace body (between the opening brace and its final closing brace).
inner = ref.split("namespace selfedit_v2 {", 1)[1]
inner = inner.rsplit("} // namespace selfedit_v2", 1)[0]
block = ("\n// Reference operator from engine-fixes/factored_v2_reference.cuh (TZ 3.1), inlined for the build.\n"
         "namespace selfedit_v2 {" + inner + "}\n\n")

anchor = "struct FactoredAdapter {"
assert anchor in text and "selfedit_v2" not in text
text = text.replace(anchor, block + anchor, 1)

old_fields = "    int* device_rank = nullptr;"
new_fields = ("    int* device_rank = nullptr;\n"
              "    selfedit_v2::Meta* device_meta = nullptr;  // rank/mode/preserve_norm live on the device\n"
              "    int* error_flag = nullptr;                 // stable storage; nonzero invalidates the request")
assert old_fields in text
text = text.replace(old_fields, new_fields, 1)

old_alloc = "            check(cudaMalloc(&adapter.device_rank, sizeof(int)));"
new_alloc = (old_alloc +
             "\n            check(cudaMalloc(&adapter.device_meta, sizeof(selfedit_v2::Meta)));"
             "\n            check(cudaMalloc(&adapter.error_flag, sizeof(int)));"
             "\n            check(cudaMemset(adapter.error_flag, 0, sizeof(int)));")
assert old_alloc in text
text = text.replace(old_alloc, new_alloc, 1)

old_free = "    if (adapter.device_rank) cudaFree(adapter.device_rank);"
new_free = (old_free +
            "\n    if (adapter.device_meta) cudaFree(adapter.device_meta);"
            "\n    if (adapter.error_flag) cudaFree(adapter.error_flag);")
assert old_free in text
text = text.replace(old_free, new_free, 1)

old_launch = """    factored_kernel<<<static_cast<unsigned>(rows), 128, 0, reinterpret_cast<cudaStream_t>(stream)>>>(
        input, adapter.left, adapter.right, adapter.device_rank, output,
        static_cast<int>(input_width), static_cast<int>(input_stride), static_cast<int>(output_width),
        adapter.gate, adapter.threshold, adapter.gate_mode, adapter.preserve_norm ? 1 : 0);"""
new_launch = """    selfedit_v2::factored_kernel<<<static_cast<unsigned>(rows), selfedit_v2::kThreads, 0,
                                   reinterpret_cast<cudaStream_t>(stream)>>>(
        input, adapter.left, adapter.right, adapter.gate, adapter.threshold, adapter.device_meta, output,
        static_cast<int>(input_width), static_cast<int>(input_stride), static_cast<int>(output_width),
        adapter.error_flag);"""
assert old_launch in text
text = text.replace(old_launch, new_launch, 1)

src.write_text(text, encoding="utf-8")
print("reference operator integrated cleanly")