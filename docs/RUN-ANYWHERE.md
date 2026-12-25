# CunCAPU — run anywhere

CunCAPU is an ONNX model (opset 17, standard ops, no custom operators) plus one shared `vocab.json`.
Every runtime does the same four steps: featurize the text ([`ONNX_CONTRACT.md`](ONNX_CONTRACT.md)) →
run the graph → argmax → rebuild the text and apply the **mandatory sentence-case rule**. Python, Node, Java, C# and Rust
have complete code with the same output (`src/cuncapu`, `examples/*`).

## 1. Platform × runtime matrix

✅ verified in release QA (end-to-end, with the `examples/*` parity programs) · 📄 documented, not CI-verified · — not available

| Runtime | Windows | macOS | Linux x64 / arm64 | Android | iOS | Browser |
|---|---|---|---|---|---|---|
| Python `onnxruntime` + `cuncapu` wrapper | 📄 | 📄 | ✅ / 📄 | — | — | — |
| Node `onnxruntime-node` (`examples/node`) | 📄 | 📄 | ✅ / 📄 | — | — | — |
| Browser `onnxruntime-web` (WASM) | — | — | — | — | — | 📄 any modern browser |
| Rust `ort` | ✅ | 📄 | 📄 | 📄 | 📄 | — |
| C# `Microsoft.ML.OnnxRuntime` | 📄 | 📄 | ✅ / 📄 | 📄 (.NET MAUI) | 📄 (.NET MAUI) | — |
| Java `ai.onnxruntime` | 📄 | 📄 | ✅ / 📄 | 📄 (`onnxruntime-android`) | — | — |
| C/C++ ORT API | 📄 | 📄 | 📄 | 📄 | 📄 | — |

Electron: use the Node path in the main process and `asarUnpack` the `.onnx`. React Native and Tauri 2 are planned (`PLATFORMS.md`).

## 2. Artifacts

| File | Profile | Use |
|---|---|---|
| `cun-capu.onnx` | base | **default** |
| `cun-capu-lite.onnx` | lite, the smallest | edge/mobile, fastest |
| `cun-capu-max.onnx` | max, the largest | when quality matters more than speed |
| `vocab.json` | shared by **all** files of one release | never mix releases |

Precision, size, parameters and SHA-256 of each file: `models/manifest.json`. A vocab from another release gives wrong ids,
often `Gather … indices out of bounds`. The pip wheel bundles base and lite only.

## 3. Download the models (Hugging Face `cun-research/CunCAPU`)

```bash
pip install -U huggingface_hub
hf download cun-research/CunCAPU --local-dir models          # older hub: huggingface-cli download ...
python -c "from huggingface_hub import snapshot_download as d; print(d('cun-research/CunCAPU', local_dir='models'))"
git lfs install                                              # git route (needs git-lfs)
git clone https://huggingface.co/cun-research/CunCAPU cuncapu-hf
```

curl on macOS / Linux:
```bash
mkdir -p models && for f in cun-capu.onnx cun-capu-lite.onnx vocab.json manifest.json; do
  curl -fL -o "models/$f" "https://huggingface.co/cun-research/CunCAPU/resolve/main/$f"; done
sha256sum models/*.onnx        # macOS: shasum -a 256 models/*.onnx  -> compare with manifest.json
```
curl on Windows (PowerShell). Use `curl.exe`, not the PowerShell `curl` alias:
```powershell
New-Item -ItemType Directory -Force models | Out-Null
foreach ($f in "cun-capu.onnx","cun-capu-lite.onnx","vocab.json","manifest.json") {
  curl.exe -fL -o "models\$f" "https://huggingface.co/cun-research/CunCAPU/resolve/main/$f" }
Get-FileHash models\*.onnx -Algorithm SHA256
```
If you need bit-stable files, pin them by SHA-256 (`SHA256SUMS`, `manifest.json`).

## 4. Python (reference, verified)

macOS / Linux (bash):
```bash
git clone https://github.com/cun-research/CunCAPU && cd CunCAPU
python3 -m venv .venv && . .venv/bin/activate          # Python >= 3.10
pip install -U pip && pip install .                    # pulls numpy + onnxruntime>=1.17
echo "hà nội là thủ đô của việt nam" | python -m cuncapu --threads 1
python examples/python/example.py
```
Windows (PowerShell 5.1 or 7):
```powershell
git clone https://github.com/cun-research/CunCAPU; cd CunCAPU
py -3 -m venv .venv                                    # or: python -m venv .venv
.\.venv\Scripts\python -m pip install -U pip; .\.venv\Scripts\python -m pip install .
$env:PYTHONUTF8 = "1"                                  # UTF-8 stdin/stdout for Python
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
"hà nội là thủ đô của việt nam" | .\.venv\Scripts\python -m cuncapu --threads 1
.\.venv\Scripts\python examples\python\example.py
```
API:
```python
from cuncapu import Restorer
with Restorer(threads=1) as r:                               # bundled base INT8
    print(r.restore("hà nội là thủ đô của việt nam"))        # Hà Nội là thủ đô của Việt Nam.
    print(r.restore("Bạn Có Khỏe Không", mode="preserve"))   # never lowers existing capitals
    print(r.tag("xin chào bạn"))                             # raw per-syllable labels
lite = Restorer(model_path="models/cun-capu-lite.onnx", threads=1)  # vocab.json must sit next to it
```
Model lookup order: `model_path`/`model_dir` > `$CUNCAPU_MODEL_DIR` > `$CUNCAPU_MODEL_PATH` > bundled models > `./models`.
An explicit path that doesn't resolve raises an error; it never silently falls back. Modes: `restore` (default), `preserve`, `stream`.

## 5. Node.js (verified)

```bash
cd examples/node && npm install                 # onnxruntime-node ^1.20 (Node 18+ LTS)
node example.mjs                                # reads ../../models/cun-capu.onnx + vocab.json
node parity.mjs                                 # compares with the Python reference
CUNCAPU_MODEL=cun-capu-lite.onnx node example.mjs
```
```powershell
cd examples\node; npm install
node example.mjs
$env:CUNCAPU_MODEL = "cun-capu-lite.onnx"; node example.mjs; Remove-Item Env:CUNCAPU_MODEL
```
`cuncapu.mjs` plus `blake2b.mjs` is a full JS port of `Restorer.restore()` with all modes. If the repo-root `models/`
has no `.onnx` files, download them there first (§3).

## 6. Browser (`onnxruntime-web`, documented, not CI-verified)

Use `cuncapu.mjs` from the Node example. It takes the `ort` module as an argument, so
`import * as ort from "onnxruntime-web"` works too:
- Point `ort.env.wasm.wasmPaths` at the `.wasm` assets. `ort.env.wasm.numThreads > 1` only works with COOP/COEP (cross-origin isolation); otherwise keep it at 1.
- Load with `await ort.InferenceSession.create(urlOrArrayBuffer, { executionProviders: ["wasm"] })`. int64 inputs are supported.
- Start with `cun-capu-lite.onnx`, the smallest download. Check one case of `examples/fixture.json` in the browsers you support.

## 7. Contract in one screen (Rust / C# / Java / C++)

| Input | dtype | shape | content |
|---|---|---|---|
| `syll_ids` | int64 | [B,T] | 0 = pad · vocab id of the NFC-lowercased syllable · OOV hash id |
| `char_ids` | int64 | [B,T,16] | `vocab.chars` ids of the lowercased syllable, ≤16 chars, 0 = pad/unknown |
| `char_mask` | float32 | [B,T,16] | 1 for real char positions |
| `feats` | float32 | [B,T,**4**] | has_digit, has_non_alnum, is_titlecase, is_upper (on the raw surface) |
| `mask` | float32 | [B,T,1] | 1 = real syllable, 0 = pad |

- **Outputs:** `punct_logits` [B,T,6] = NONE `,` `.` `:` `?` `!` (the mark goes after the syllable). `case_logits` [B,T,5] = lower, capital, upper, capital_1, upper_-1.
- **Syllables:** NFC → split on whitespace → strip the `_LEAD_STRIP`/`_TRAIL_STRIP` sets (`features.py`) → drop tokens with no letter or digit.
- **OOV id:** `1 + len(vocab.syll) + u64_le(blake2b(utf8(lower), digest_size=8)) % hash_buckets`. The modulo is **unsigned**.
- **Long input:** up to 512 syllables is one call. Longer input uses 512-syllable windows with step 256, keeping labels at local [128,384) (first window from 0, last window to its end). This equals one full pass.
- **Mandatory post-rule:** uppercase the first letter of the text and of the syllable after every `. ? !`. **Never** uppercase after `,` or `:`. Leave digit+unit tokens (`50kg`) and tokens with inner capitals (`iPhone`) as they are. The case head predicts intrinsic case only (names, acronyms).
- **Numbers, dates, versions, paths:** they are model syllables (context), but their text is copied verbatim and never re-cased.

Each harness feeds `examples/fixture.json` (written by the Python reference, `python examples/make_fixture.py`) to the shipped model and must reproduce every argmax, every BLAKE2b OOV id and every restored text (exit 0). The complete ports to copy are `examples/rust/src/cuncapu.rs`, `examples/csharp/CunCapu.cs` and `examples/java/CunCapu.java`. The snippets below show only the model call.

Rust (verified: `examples/rust`, `cargo run --release`, Windows 11 x64 / MSVC; on Linux the `download-binaries` build also needs `pkg-config` + `libssl-dev`):
```rust
// Cargo.toml: ort = "2.0.0-rc.10", blake2 = "0.10", unicode-normalization = "0.1"
use ort::{session::Session, value::Tensor};
use blake2::{Blake2bVar, digest::{Update, VariableOutput}};
fn oov_id(lower: &str, n_vocab: u64, buckets: u64) -> i64 {
    let mut h = Blake2bVar::new(8).unwrap(); h.update(lower.as_bytes());
    let mut d = [0u8; 8]; h.finalize_variable(&mut d).unwrap();
    (1 + n_vocab + u64::from_le_bytes(d) % buckets) as i64
}
let mut s = Session::builder()?.with_intra_threads(1)?.commit_from_file("models/cun-capu.onnx")?;
let t = syll_ids.len();                                           // one window, t <= 512
let out = s.run(ort::inputs![
    "syll_ids"  => Tensor::from_array(([1, t], syll_ids))?,       // Vec<i64>
    "char_ids"  => Tensor::from_array(([1, t, 16], char_ids))?,   // Vec<i64>
    "char_mask" => Tensor::from_array(([1, t, 16], char_mask))?,  // Vec<f32>
    "feats"     => Tensor::from_array(([1, t, 4], feats))?,       // Vec<f32>
    "mask"      => Tensor::from_array(([1, t, 1], mask))?,        // Vec<f32>
])?;
let (_, punct)  = out["punct_logits"].try_extract_tensor::<f32>()?;  // flat 1*t*6
let (_, casing) = out["case_logits"].try_extract_tensor::<f32>()?;   // flat 1*t*5
```
C# (verified: `examples/csharp`, `dotnet run -c Release`, .NET 8, Linux x64):
```csharp
// dotnet add package Microsoft.ML.OnnxRuntime ; BLAKE2b-8: dotnet add package SauceControl.Blake2Fast (Blake2Fast.Blake2b.ComputeHash(8, bytes))
using System.Linq; using Microsoft.ML.OnnxRuntime; using Microsoft.ML.OnnxRuntime.Tensors;
using var s = new InferenceSession("models/cun-capu.onnx", new SessionOptions { IntraOpNumThreads = 1 });
int T = syllIds.Length;                                           // one window, T <= 512
var feed = new List<NamedOnnxValue> {
  NamedOnnxValue.CreateFromTensor("syll_ids",  new DenseTensor<long>(syllIds,   new[] {1, T})),
  NamedOnnxValue.CreateFromTensor("char_ids",  new DenseTensor<long>(charIds,   new[] {1, T, 16})),
  NamedOnnxValue.CreateFromTensor("char_mask", new DenseTensor<float>(charMask, new[] {1, T, 16})),
  NamedOnnxValue.CreateFromTensor("feats",     new DenseTensor<float>(feats,    new[] {1, T, 4})),
  NamedOnnxValue.CreateFromTensor("mask",      new DenseTensor<float>(mask,     new[] {1, T, 1})) };
using var res = s.Run(feed);
var punct  = res.First(r => r.Name == "punct_logits").AsTensor<float>();  // [1,T,6]
var casing = res.First(r => r.Name == "case_logits").AsTensor<float>();   // [1,T,5]
// OOV: BinaryPrimitives.ReadUInt64LittleEndian(digest) % (ulong)hashBuckets ; NFC: text.Normalize()
```
Java (verified: `examples/java/run.sh`, JDK 17, Linux x64):
```java
// Maven com.microsoft.onnxruntime:onnxruntime (Android: onnxruntime-android); BouncyCastle for BLAKE2b
OrtEnvironment env = OrtEnvironment.getEnvironment();
OrtSession.SessionOptions so = new OrtSession.SessionOptions(); so.setIntraOpNumThreads(1);
try (OrtSession s = env.createSession("models/cun-capu.onnx", so)) {
  long T = syllIds.length;                                        // one window, T <= 512
  Map<String, OnnxTensor> feed = Map.of(
    "syll_ids",  OnnxTensor.createTensor(env, LongBuffer.wrap(syllIds),   new long[]{1, T}),
    "char_ids",  OnnxTensor.createTensor(env, LongBuffer.wrap(charIds),   new long[]{1, T, 16}),
    "char_mask", OnnxTensor.createTensor(env, FloatBuffer.wrap(charMask), new long[]{1, T, 16}),
    "feats",     OnnxTensor.createTensor(env, FloatBuffer.wrap(feats),    new long[]{1, T, 4}),
    "mask",      OnnxTensor.createTensor(env, FloatBuffer.wrap(mask),     new long[]{1, T, 1}));
  try (OrtSession.Result r = s.run(feed)) {                       // close feed tensors afterwards
    float[][][] punct  = (float[][][]) r.get("punct_logits").get().getValue();  // [1][T][6]
    float[][][] casing = (float[][][]) r.get("case_logits").get().getValue();   // [1][T][5]
  }
}
// OOV: new Blake2bDigest(64) -> 8 bytes LE -> Long.remainderUnsigned(v, hashBuckets); NFC: java.text.Normalizer
```
C/C++: see the `Ort::Session` sketch in [`INTEGRATION.md`](INTEGRATION.md). Same tensors; NFC via ICU, BLAKE2b via libb2.

### Input tips

- Subtitles / ASR segments / hard-wrapped text: pass the whole text, not one line at a time. Soft line breaks are
  detected for each blank-line paragraph, and every newline stays in place. If you know the answer, pass it:
  `join_lines=True` (CLI `--join-lines`) when every line break is a soft wrap, `join_lines=False` (CLI `--no-join-lines`)
  when every line stands on its own, such as a file with one sentence per line. Both also save the detection run.
- In a text of several lines a heading or list item gets no mark at its end unless the model is sure. A line restored
  alone has no such context and gets one more easily.
- Fenced code blocks and subtitle time lines come back unchanged.
- ALL CAPS, Title Case and no-diacritics input are handled by the model (trained on those
  surface forms); no need to lowercase first.

## 8. Performance tuning

Latency, throughput, cold start and RAM of each file (CPU, 1 thread, full Python API) are in the README runtime
table and in `docs/BENCHMARK.md`.

- **Threads:** use 1 intra-op thread per session (`Restorer(threads=1)`, `--threads 1`, `SetIntraOpNumThreads(1)`,
  `with_intra_threads(1)`, `setIntraOpNumThreads(1)`). For more throughput, add processes or workers, each with its own session.
  `threads=0` lets ORT pick.
- **Profile:** base is the default. `lite` is smaller and faster, `max` is larger and slower. The quality of each one
  is in `docs/BENCHMARK.md`.
- **Static INT8 = batch-safe:** fixed QDQ activation scales mean batched and batch=1 runs give the same labels.
  Pad with `syll_ids=0` and `mask=0`. On CPU, batching is not faster for this model, so the reference runs one window per call.
- **Warm-up:** create the session once at startup and run one dummy call (e.g. `"xin chào"`) before serving.
  Never create a session per request.
- **Browser:** WASM stays single-threaded without COOP/COEP. Prefer lite for page weight.

## 9. Parity checklist (`tests/golden.json`)

Each case is `{text, syllables, tags:[{syllable,punct,case}], restored}`, generated from the shipped artifact at release time.
More cases of `restored`, with options: list `restore` in `examples/fixture.json`.
- [ ] `syllables`: your splitter (NFC, exact strip sets, letter/digit-less tokens dropped, lowercased) matches.
- [ ] `tags`: argmax `punct`/`case` labels match for every case. **Required for every port.**
- [ ] `restored`: your reconstruction plus the sentence-case post-rule matches (`restore` mode).
- [ ] The `.onnx` and `vocab.json` come from the same release (SHA-256 in `manifest.json`).
- [ ] Input over 512 syllables: the windowed result equals one full pass (`test_long_input_windows_equal_single_pass`).
- [ ] `xin chào, tôi là nam, rất vui được gặp bạn` keeps `, tôi` and `, rất` lowercase.
- [ ] `giá tăng 2% so với năm ngoái` contains `2%` exactly once; `1945`, dates and URLs come back unchanged.
- [ ] NFD input (e.g. typed on macOS) gives the same output as NFC.

Reference suite: `pip install pytest && pytest tests -q`.

## 10. Troubleshooting

- `Gather … indices out of bounds` → the vocab is from another release.
- Sentence starts are lowercase → you skipped the post-rule. Capital after a comma → you uppercased after `,`/`:` (don't).
- Odd output only on long text → your windows have no 128-syllable context per side.
- Garbled Vietnamese in the Windows console → set up UTF-8 (§4).
