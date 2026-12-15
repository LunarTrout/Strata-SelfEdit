# CPU static acceptance: cb484 trusted-dormant terminal link proof (web_of_lies-0 research prep)

Owner task: **static acceptance only** of the terminal proof — no rebuild, no run. V100 is busy with the working
Strata (15496/16384 MiB); a separate GO is asked from Vlad. Nothing stopped; Goal/server/keys/weights/holdout
untouched.

## Artifact + SHAs (all verified independently against owner-stated values)

| file | SHA-256 | check |
|---|---|---|
| `strata-l23-scientific-build-trusted-dormant-98f08860-20261215\build\out\strata.exe` | `2AD54463A51EA3DCCE5DC7009CF5670BAAF0C0875DA4E466BBFF0C99D024E46E` (87822336 B) | PASS |
| `strata-l23-dev-wol0-research-prep-20261215\BUILD_IDENTITY.json` | `D78C6B1AD7E8D5955693D01E11242FBF94EC89DBF8D927F0B94B153151A402DF` | PASS |
| `…\ninja-build.log` | `28DE289022FD4692CB2126B34016FBB980F90A958151FA79CFFF51796211D79E` | PASS |
| `…\local_wol0.py` | `3E310030C40AB228F7DEF545DB1B8A26C423D1E563DE4BEB0D5BA0DF0D051869` | PASS |

## Static content consistency

- `BUILD_IDENTITY.json`: `case=web_of_lies-0`, `binary_sha=2ad54463…` (matches exe), `binary_bytes=87822336`,
  `exit=0`, `pe=PE32+ AMD64`, `native_executable=true`, `status=LINK_EXITED_NO_ENGINE_RUN`,
  `approval_to_run=false`, `evidence_class=local_research_only_unsigned`. Consistent with "separate GO from Vlad"
  and "not production/donor/A1".
- `ninja-build.log` tail: `[149/149] Linking CXX executable out\strata.exe` — confirms the [149/149] link, exit 0.
- Build is isolated cb484 local research-only, SM70 (V100), PE32+ AMD64, 87822336 B.
- `local_wol0.py` (static read, not run) is scope-aligned: `EXPECTED_GEN=caff0ac9…` matches BUILD_IDENTITY
  `sha256_gen`; `ids=struct.unpack("<352I")` → 352 IDs; `GEN 500 top_k=20`; `collect_native` requires `code==0`
  and `eof is True` (clean DRAIN/EOF/code0); `Scope(...352,1,...4096,2048)` → row352→emitted ordinal1, width 2048
  (L23); dual OFF gates rechecked before READY; no legacy A0 GEN provided to the child.

## First scope (per owner)

ONE `web_of_lies-0`, 352 IDs, GEN 500, ordinary spec, no HOLD, row352→emitted ordinal1, dual OFF, finite x/y,
clean DRAIN/EOF/code0. **Not** production, not donor for promotion, not A1.

## Verdict

`CB484_TRUSTED_DORMANT_TERMINAL_LINK_STATIC_ACCEPTANCE_OK` — all four SHAs match owner-stated values; BUILD_IDENTITY
and ninja log are internally consistent with the stated scope and `LINK_EXITED_NO_ENGINE_RUN` / `approval_to_run=false`.
Static acceptance complete; no rebuild, no run, no GPU. The DEV OFF on a free V100 awaits Vlad's separate GO.

## Static inventory of the prep dir (read-only)

The prep dir holds 12 files (owner listed 3). Notable: `expected_prompt.u32le` = **1408 B = 352 × 4**, which
independently confirms the **352 IDs** scope from the binary artifact (matches `local_wol0.py`'s
`struct.unpack("<352I")` and owner's "352 IDs"). Also present: `prereg.json` (`AC6B3D10…`, source_sha referenced by
`local_wol0.py`), `expected_gen.txt` (`2B16BA48…`), `generate.cpp` (`9030FB73…`), `native-local-wol0.patch`
(`615B0018…`), `test_local_wol0.py` (`E9B60413…`), `link-local-research.cmd/.py`, `native_build.once`. The three
owner-listed SHAs (BUILD_IDENTITY, ninja-build.log, local_wol0.py) match exactly.

### prereg.json binding (read-only) — fully consistent

`prereg.json` binds consistently across all artifacts: `source_sha=82d57f2e…` **matches** the value `local_wol0.py`
enforces; `prompt_sha=0238544e…` matches `expected_prompt.u32le`; `request_sha=caff0ac9…` matches BUILD_IDENTITY
`sha256_gen` and `local_wol0.py` `EXPECTED_GEN`; `native_source_sha=9030fb73…` matches `generate.cpp`. Scope fields:
`case=web_of_lies-0`, `cap=500`, `row=352`, `ordinal=1`, `prompt_count=352`, `nx=4096`, `ny=2048` (L23 width),
`hold_id=-1`/`hold_n=-1` (no HOLD), greedy sampling (`temperature=0`, `top_k=20`, `top_p=1.0`, zero penalties).
Gate fields: `dispatch_authorized=false`, `native_run=false`, `evidence_class=local_research_only_unsigned` — the
DEV OFF prep is internally consistent and awaits the GO.