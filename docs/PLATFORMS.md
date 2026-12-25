# Platform support

The product is the ONNX model (`models/cun-capu.onnx`, `cun-capu-max.onnx`,
`cun-capu-lite.onnx` + one shared
`vocab.json`). Implement `docs/ONNX_CONTRACT.md` featurization in your
runtime of choice; step-by-step for each platform:
[`INTEGRATION.md`](INTEGRATION.md).

| Platform | Status | How |
|---|---|---|
| Python (onnxruntime) | **Verified** (reference) | `pip install .` wrapper, or direct ORT |
| Node.js (onnxruntime-node) | **Verified** | `examples/node/cuncapu.mjs` + `example.mjs` (vendored BLAKE2b, profile via `CUNCAPU_MODEL`) |
| Electron | Experimental | onnxruntime-node in main process, asarUnpack the .onnx |
| Web / WASM | Experimental | onnxruntime-web + `examples/node/cuncapu.mjs` (see INTEGRATION.md) |
| C / C++ | Experimental | ORT C++ API + contract featurization port |
| Rust | **Verified** | `examples/rust`: full port and parity program (Windows x64) |
| C# (.NET) | **Verified** | `examples/csharp`: full port and parity program (.NET 8, Linux x64) |
| Java / Android | **Verified** | `examples/java`: full port and parity program (JDK 17, Linux x64); Android uses `onnxruntime-android` |
| React Native | Planned | onnxruntime-reactnative + JS featurization |
| Tauri 2 | Planned | Rust `ort` in the backend; JS encoder in the frontend |

Only Verified rows were executed end-to-end during release QA.
Relocation: copy any `.onnx` together with the release's `vocab.json` (and
`manifest.json` for hashes) anywhere; no absolute paths are baked into the
model. All model files of a release share the same `vocab.json` — never
mix a model file with another release's vocab.
