# Platform support

The product is the ONNX model (`models/cun-capu.onnx`, `cun-capu-max.onnx`,
`cun-capu-lite.onnx` + one shared
`vocab.json`). Implement `docs/ONNX_CONTRACT.md` featurization in your
runtime of choice; step-by-step for each platform:
[`INTEGRATION.md`](INTEGRATION.md).

| Platform | Status | How |
|---|---|---|
| Python (onnxruntime) | **Verified** (reference) | `pip install .` wrapper, or direct ORT |
| Node.js (onnxruntime-node) | **Verified** | `examples/node/example.mjs` (vendored BLAKE2b, profile via `CUNCAPU_MODEL`) |
| Electron | Experimental | onnxruntime-node in main process, asarUnpack the .onnx |
| Web / WASM | Experimental | onnxruntime-web + the Node example's JS encoder (see INTEGRATION.md) |
| C / C++ | Experimental | ORT C++ API + contract featurization port |
| Rust | **Verified (ONNX call)** | `examples/rust` parity harness (Windows x64); featurization port is yours |
| C# (.NET) | **Verified (ONNX call)** | `examples/csharp` parity harness (.NET 8, Linux x64) |
| Java / Android | **Verified (ONNX call)** | `examples/java` parity harness (JDK 17, Linux x64); Android uses `onnxruntime-android` |
| React Native | Planned | onnxruntime-reactnative + JS featurization |
| Tauri 2 | Planned | Rust `ort` in the backend; JS encoder in the frontend |

Only Verified rows were executed end-to-end during release QA.
Relocation: copy any `.onnx` together with the release's `vocab.json` (and
`manifest.json` for hashes) anywhere; no absolute paths are baked into the
model. All four artifacts in a release share the same `vocab.json` — never
mix a model file with another release's vocab.
