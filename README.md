# Strata SelfEdit

Private source snapshot from the Windows StrataPortable installation. Experimental Qwen weight editing and evaluation. The repository does not establish that recursive improvement has been achieved.

## Layout

- SelfEditMCP contains the MCP server, evaluation contract, research tools, tests and selected manifests.
- SelfEditMCP/strata-test-src contains the customized Strata source tree. Engine code lives in engine/src. Upstream license files are retained.
- Strata/runtime/bin contains the deployed server code, CLI and utilities.
- Pi/extensions contains the writer extensions from the main Pi profile. SelfEditMCP/pi-trials/extensions contains the separate test harness.
- The active launch profile is Run-Strata-Swift-Qwen4-SelfEdit-512K.bat.

## Restore

Use a compatible StrataPortable installation on Windows. The source snapshot is not a standalone distribution. Review machine-specific absolute paths in configs and scripts. Restore the matching external Python runtime, CUDA dependencies, Swift weights, shared PLE table and tokenizer. The custom executable from the private release belongs in SelfEditMCP/strata-test-build/diagnostics-hot/strata.exe. Its SHA-256 is 340D9B7E5B7E116EA9E14820EABC2F33378D1D69CD5820D906B6C2F0167C2545. The local build recipe is SelfEditMCP/build-hot-selfedit.bat.

For the writer install Pi/extensions in the Pi agent profile, reconnect the project MCP configuration, and review SelfEditMCP/EVALUATION.md and SelfEditMCP/docs/ADAPTER-METHODOLOGY.md. Session-specific state and private credentials must be configured locally.

Weights, live adapter bindings, trials, activations, chats, authentication files, generated caches and archived benchmark runs are excluded. Some diagnostic scripts require local evidence files. Do not treat a historical trial as fresh evidence.
