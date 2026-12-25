// CunCAPU from Node.js with onnxruntime-node; the implementation is cuncapu.mjs.
// Run:  npm install   (in this folder), then: node example.mjs
import ort from "onnxruntime-node";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { Restorer } from "./cuncapu.mjs";

const modelDir = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "models");
const vocab = JSON.parse(readFileSync(join(modelDir, "vocab.json"), "utf-8"));
// Mặc định: balanced INT8 (khuyên dùng). Đổi bản nén:
//   CUNCAPU_MODEL=cun-capu-lite.onnx node example.mjs
//   CUNCAPU_MODEL=cun-capu-max.onnx node example.mjs
const modelFile = process.env.CUNCAPU_MODEL ?? "cun-capu.onnx";
const restorer = new Restorer(ort, await ort.InferenceSession.create(join(modelDir, modelFile)), vocab);
for (const text of [
  "xin chào hôm nay bạn thế nào",
  "hà nội là thủ đô của việt nam",
  "bạn có khỏe không hôm nay",
  "xin chào tôi là nam rất vui được gặp bạn hôm nay chúng ta sẽ học về lịch sử việt nam",
  "hôm nay chính phủ họp bàn về việc xây dựng thêm\nnhiều trường học mới ở các tỉnh miền núi phía bắc",
]) {
  console.log(text, "->", await restorer.restore(text));
}
