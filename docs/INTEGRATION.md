# Use CunCAPU

One library in Rust (`rust/`) does all of the work: it splits the text, runs the model and puts the marks and capitals in.
It needs no ONNX Runtime and no network. Everything below is the same code and gives the same text.

| You have | Take | From |
|---|---|---|
| Python 3.10+, Linux x86-64 or Windows x64 | the wheel, models included | [release](https://github.com/cun-research/CunCAPU/releases) |
| Windows x64, no Python | `cuncapu-<version>-windows-x64.zip`: `cuncapu.exe`, `cuncapu.dll`, `cuncapu.h`, models | release |
| Android ARM64 | `cuncapu-<version>-android-arm64.zip`: `libcuncapu.so`, the program `cuncapu`, `cuncapu.h`, models | release |
| Browser, Node.js, Electron | `cuncapu.wasm` and `examples/web/cuncapu.mjs` | release, this repository |
| Rust | the crate in `rust/` | this repository |
| Another platform | `cargo build --release` in `rust/`, or run the ONNX file yourself | this repository |

Only the models: [Hugging Face](https://huggingface.co/cun-research/CunCAPU), `hf download cun-research/CunCAPU --local-dir models`.

## Models

`cun-capu.onnx` (default), `cun-capu-lite.onnx` (small and fast) and `cun-capu-max.onnx` (best and slowest) share one
`vocab.json`. Keep it in the folder of the model and never use that of another release. Sizes and SHA-256: `manifest.json`.
A model that is asked for and not found is an error, another one never takes its place.

## Python

```bash
pip install cuncapu-<version>-cp310-abi3-<platform>.whl     # or `pip install .` here, which needs Rust
```

```python
from cuncapu import Restorer

r = Restorer()                                      # or model_path="models/cun-capu-lite.onnx"; also $CUNCAPU_MODEL_DIR
r.restore("hà nội là thủ đô của việt nam")          # 'Hà Nội là thủ đô của Việt Nam.'
r.restore(text, mode="preserve")                    # only adds; "stream": for pieces of a longer text
r.restore(text, ensure_final_period=True)
r.restore_batch(texts)                              # on all of the processor, or Restorer(threads=4)
r.tag("xin chào bạn")                               # the labels of the model
```

Threads may share one `Restorer`. Give it a text of several lines in one piece: the model reads the line breaks and decides
if a sentence ends there. `join_lines=True` reads them as spaces, `join_lines=False` reads every line alone.

## Command line

`cuncapu` comes with the wheel and with the Windows and Android packages. The program looks for the folder `models` beside itself.

```bash
echo "hà nội là thủ đô của việt nam" | cuncapu
cuncapu --model-path models/cun-capu-lite.onnx in.txt > out.txt     # `cuncapu --help` lists the options
```

Files are UTF-8. In an old Windows console run `chcp 65001` first. On Android the program runs in Termux or `adb shell`,
from a folder that allows programs (`$HOME` in Termux, `/data/local/tmp` with adb).

## C, C++ and every language that can call C

`cuncapu.h` has five functions; link `cuncapu.dll` or `libcuncapu.so`.

```c
cuncapu *m = cuncapu_load("models");           /* NULL: no such model */
char *text = cuncapu_restore(m, "hà nội là thủ đô của việt nam", NULL);
puts(text);
cuncapu_free_text(text);
cuncapu_free(m);
```

One `cuncapu` belongs to one thread at a time; load one per thread. `cuncapu_from_bytes` takes the contents of the files, for
apps that keep them inside of their package.

- **C#**: `examples/csharp/Restorer.cs`, with `cuncapu.dll` beside your program.
- **Java, Kotlin, Android**: `examples/java/Restorer.java` with [JNA](https://github.com/java-native-access/jna). In an
  Android app put `libcuncapu.so` in `src/main/jniLibs/arm64-v8a/`, use `net.java.dev.jna:jna:<version>@aar`, and copy the
  models from the assets to `getFilesDir()`.

## Browser, Node.js, Electron

```js
import { load } from './cuncapu.mjs';
const restore = await load(wasm, onnx, vocab);     // contents of cuncapu.wasm, cun-capu.onnx, vocab.json
restore('hà nội là thủ đô của việt nam');
```

`examples/web/index.html` is a page, `examples/web/example.mjs` a Node program. The model runs in the page itself: no
server sees the text. For long texts put it in a Web Worker.

## Rust

```toml
cuncapu = { git = "https://github.com/cun-research/CunCAPU", tag = "v<version>" }
```

```rust
let mut r = cuncapu::Restorer::load("models")?;    // clone() for another thread: it shares the model
println!("{}", r.restore("hà nội là thủ đô của việt nam", &cuncapu::Options::default())?);
```

## The ONNX file in your own runtime

The files are plain ONNX (opset 17) and run in ONNX Runtime. What goes in and what to do with the result:
[ONNX_CONTRACT.md](ONNX_CONTRACT.md). `tests/golden.json` has texts with the right output to compare with.

## What was tried

Linux x86-64: wheel, program, C, C#, Java and Node.js examples. Windows x64: tests, wheel and program on every release.
Android ARM64: program and library on a phone. The web module: in Node.js on Linux and Android; the example page was not opened in a browser. Everything else should work and was not tried.
