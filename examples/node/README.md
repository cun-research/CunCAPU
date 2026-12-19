# Node.js example — Verified

`example.mjs` implements the full contract in plain JS (NFC, syllable
stripping with the exact strip sets from `src/cuncapu/features.py`, vocab/hash
featurization via vendored `blake2b.mjs`, two-head ONNX session, 512/256 (128 context)
sliding windows run one chunk at a time, case/punct reconstruction +
sentence-cap post-rule) against the shipped models, and its output matches
the Python reference during release QA.

```bash
cd examples/node && npm install && node example.mjs

# switch artifact (balanced INT8 is the default):
CUNCAPU_MODEL=cun-capu-lite.onnx node example.mjs        # lite INT8
CUNCAPU_MODEL=cun-capu-max.onnx node example.mjs           # balanced FP32
```

All four files share the single `models/vocab.json` of the release — never
pair a model with another release's vocab. See `docs/INTEGRATION.md` for the
full parity checklist and other runtimes (browser/WASM, Electron, C++, Rust).
