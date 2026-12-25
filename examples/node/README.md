# Node.js example — Verified

`cuncapu.mjs` implements the full contract (`docs/ONNX_CONTRACT.md`) in plain JS:
the same output as `Restorer.restore()` in Python, with all modes. BLAKE2b is in
`blake2b.mjs`. `example.mjs` shows the use, `parity.mjs` compares the output with
the Python reference during release QA.

```bash
cd examples/node && npm install && node example.mjs
node parity.mjs                                          # exit 0 = no difference

# switch artifact (balanced INT8 is the default):
CUNCAPU_MODEL=cun-capu-lite.onnx node example.mjs        # lite INT8
CUNCAPU_MODEL=cun-capu-max.onnx node example.mjs           # balanced FP32
```

All four files share the single `models/vocab.json` of the release — never
pair a model with another release's vocab. See `docs/INTEGRATION.md` for the
full parity checklist and other runtimes (browser/WASM, Electron, C++, Rust).
