# CunCAPU integration guide (Python, Node.js, C/C++, Rust, C#, Web/WASM)

The product is the ONNX model + `vocab.json`. Every runtime below implements
the same contract in [`ONNX_CONTRACT.md`](ONNX_CONTRACT.md) (featurization,
sliding windows, reconstruction). If your client reproduces the contract,
results match the Python reference exactly; if it only runs the graph, you
get label-level output (`punct_logits`/`case_logits`) and do reconstruction
yourself.

## Artifact matrix (standardized naming — same in GitHub, Hugging Face, pip)

One `vocab.json` is **shared by all files** in a release. Never pair an
.ONNX file with a `vocab.json` from another release: ids will be wrong
(ORT may even fail with a Gather out-of-bounds error).

| File | Profile | Precision | Use |
|---|---|---|---|
| `cun-capu.onnx` | balanced (hidden 320, 7 TCN blocks) | INT8 static (QDQ) | **default / recommended** |
| `cun-capu-max.onnx` | balanced | FP32 | max fidelity reference, debugging |
| `cun-capu-lite.onnx` | compact (hidden 160, 6 TCN blocks) | INT8 static (QDQ) | edge/mobile, fastest |

Sizes, params and sha256 for every file: `models/manifest.json`
(`artifacts[]`). The pip wheel bundles only the two INT8 files; FP32 files
ship in the GitHub release zip and on Hugging Face.

Download from Hugging Face (one folder with all files + vocab):

```python
from huggingface_hub import snapshot_download
model_dir = snapshot_download("cun-research/CunCAPU")  # contains vocab.json + *.onnx
```

## Python (verified reference)

```bash
pip install .            # from the GitHub repo, or pip install cuncapu
python -m cuncapu --help # CLI: stdin/files -> restored text, same number of lines
```

```python
from cuncapu import Restorer, restore

r = Restorer(model_dir="models")                 # or model_path=".../cun-capu.onnx"
print(r.restore("hà nội là thủ đô của việt nam"))  # Hà Nội là thủ đô của Việt Nam.
print(r.restore("bạn có khỏe không hôm nay", mode="preserve"))
print(r.tag("xin chào bạn"))                     # [TaggedSyllable(...), ...]
r.close()
```

- Resolution order: explicit `model_path`/`model_dir` > `$CUNCAPU_MODEL_DIR`
  > `$CUNCAPU_MODEL_PATH` > bundled package models > `./models`. An explicit
  path that does not resolve is an error (never a silent fallback).
- `threads=0` lets ORT pick; set `threads=1` for deterministic latency.
- Modes: `restore` (full edits + sentence caps), `preserve` (never lowers
  existing capitals; only fills lowercase/missing marks), `stream`
  (preserve semantics, never forces a final period — buffer whole sentences
  yourself).
- Pass a text of several lines as a whole. Soft line breaks are detected;
  `join_lines=True` or `False` decides it yourself (see the contract,
  "Lines and paragraphs").

## Node.js (verified — onnxruntime-node)

Full working example: [`examples/node/example.mjs`](../examples/node/example.mjs)
with the port in [`cuncapu.mjs`](../examples/node/cuncapu.mjs) (includes vendored
BLAKE2b for OOV hashing; no other deps).

```bash
cd examples/node && npm install && node example.mjs
CUNCAPU_MODEL=cun-capu-lite.onnx node example.mjs   # switch profile
```

Skeleton (see the example for mandatory featurization details):

```js
import ort from "onnxruntime-node";

const session = await ort.InferenceSession.create("models/cun-capu.onnx");
const out = await session.run({
  syll_ids:  new ort.Tensor("int64", syllIds, [1, T]),
  char_ids:  new ort.Tensor("int64", charIds, [1, T, 16]),
  char_mask: new ort.Tensor("float32", charMask, [1, T, 16]),
  feats:     new ort.Tensor("float32", feats, [1, T, 4]),
  mask:      new ort.Tensor("float32", mask, [1, T, 1]),
});
const punct = out.punct_logits.data; // Float32Array [T*6], argmax per syllable
```

Electron: run the session in the main process and `asarUnpack` the `.onnx`
file; the JS featurization above works unchanged.

## Browser / WebAssembly (onnxruntime-web)

Same contract and the same `cuncapu.mjs` as the Node example: pass the
`onnxruntime-web` module instead of `onnxruntime-node`. Notes:

- `ort.env.wasm.wasmPaths` must point at the `.wasm` assets; multi-threading
  (`ort.env.wasm.numThreads > 1`) requires cross-origin isolation
  (COOP/COEP headers) — otherwise stay at 1 thread.
- int64 tensors are supported by the WASM backend.
- Load the model with `InferenceSession.create(urlOrBuffer)`; the FP32
  balanced file is the safest first choice in-browser (no INT8 kernel
  coverage surprises), compact INT8 for size-sensitive pages.
- Status: implementable from the contract today; not part of release QA.

## C / C++ (experimental sketch)

Use the ONNX Runtime C++ API (`Ort::Session`), CPU provider, one chunk per
`Run` call. Featurization must be ported from `src/cuncapu/features.py`
(NFC normalization needs your Unicode library of choice, e.g. ICU).

```cpp
Ort::Env env; Ort::SessionOptions so;
so.SetIntraOpNumThreads(1);
Ort::Session sess(env, L"cun-capu.onnx", so);
// per window (≤512 syllables, see contract "Long inputs"):
//   inputs: syll_ids int64 [1,T], char_ids int64 [1,T,16],
//           char_mask float32 [1,T,16], feats float32 [1,T,4], mask float32 [1,T,1]
//   outputs: punct_logits float32 [1,T,6], case_logits float32 [1,T,5]
```

## Rust

Full port: [`examples/rust/src/cuncapu.rs`](../examples/rust/src/cuncapu.rs)
(crates `ort`, `blake2`, `regex`, `unicode-normalization`, `serde_json`).
`cargo run --release` in `examples/rust` compares it with the Python reference.

## C# (.NET)

Full port: [`examples/csharp/CunCapu.cs`](../examples/csharp/CunCapu.cs)
(NuGet `Microsoft.ML.OnnxRuntime`, `SauceControl.Blake2Fast`). `dotnet run -c
Release` in `examples/csharp` compares it with the Python reference.

## Java

Full port: [`examples/java/CunCapu.java`](../examples/java/CunCapu.java) (Maven
`onnxruntime`, `bcprov-jdk18on`, `gson`). `examples/java/run.sh` compares it with
the Python reference.

## Go

Community bindings (e.g. `onnxruntime-go`) can load the graph, but int64
tensor ergonomics vary by binding maturity — treat as experimental and
validate against `tests/golden.json` before shipping.

## Rules that must hold on every platform (parity checklist)

1. NFC-normalize input; split syllables and strip exactly the
   `_LEAD_STRIP`/`_TRAIL_STRIP` sets in `features.py` (see contract doc).
2. Vocab ids and char ids from the **lowercased** syllable; the 4 features
   from the **raw-surface** syllable. OOV: `1 + len(vocab.syll) +
   blake2b(utf8(lower), digest_size=8) LE mod hash_buckets`.
3. Long text: one call per ≤512 syllables; longer input uses 512-syllable
   windows advancing by 256 and keeps labels [128, 384) of each window (first
   window from 0, last to its end) — identical to a single full pass. The
   INT8 files are *statically* quantized, so batching is safe (it is not
   faster on CPU for this model, so the reference runs one window per call).
4. Reconstruction: apply the case label to the lowercased syllable, attach
   the punct mark with no preceding space, then the **mandatory sentence-case
   rule**: uppercase the first letter of the text and of the syllable after
   every `. ? !`. The model predicts *intrinsic* case (names, acronyms) only,
   so never uppercase after `,`/`:` yourself. Tokens like `50kg` and `iPhone`
   keep their case (see contract doc). The reference wrappers also do
   span-preserving reconstruction (code, URLs, emails protected; numbers,
   dates, paths sent to the model but copied verbatim). `tests/golden.json`
   and `examples/fixture.json` pin the reference behavior — validate your port
   against them.
5. Text of several lines: soft wraps, line ends, fenced code and subtitle time
   lines follow "Lines and paragraphs" in the contract. A port that works line
   by line gives other results.

## Troubleshooting

- `Gather ... indices out of bounds`: vocab/model mismatch (see matrix
  above) — use the `vocab.json` shipped with your `.onnx` file.
- Odd capitals or missing periods only on long inputs: you cut the text
  into windows without context. Follow rule 3.
- Sentence starts are lowercase: you skipped the sentence-case rule (rule 4).
- Output differs only on already-capitalized or punctuated input: you are
  comparing raw-ONNX labels against wrapper `restore()` output — use
  `tag()`-level comparison, or implement modes from the contract.
- Wrong results on macOS/tokens typed with decomposed accents: you skipped
  NFC normalization.
