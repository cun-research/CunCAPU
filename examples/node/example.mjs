// CunCAPU from Node.js with onnxruntime-node — implements docs/ONNX_CONTRACT.md.
// Run:  npm install onnxruntime-node   (in this folder), then: node example.mjs
import ort from "onnxruntime-node";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { hashBucket } from "./blake2b.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const modelDir = join(here, "..", "..", "models");
const vocab = JSON.parse(readFileSync(join(modelDir, "vocab.json"), "utf-8"));
// Khớp đúng _LEAD_STRIP/_TRAIL_STRIP trong src/cuncapu/features.py (đừng rút gọn:
// thiếu ký tự là lệch syllable so với reference Python).
const LEAD = new Set([...'([{\u201c\u2018\u201e\u201a\u2039\u300c\u300e\u300a\u3010\u301d"\'`\u00ab']);
const TRAIL = new Set([...'.,;:?!)]}%\u201d\u2019\u203a\u300d\u300f\u300b\u3011\u301e"\u00bb']);
const MAX_CHARS = vocab.max_chars ?? 16;
const PUNCT = ["NONE", ",", ".", ":", "?", "!"];
const CASES = ["lower", "capital", "upper", "capital_1", "upper_-1"];

function capuSyllables(text) {
  const out = [];
  for (const tok of text.normalize("NFC").split(/\s+/).filter(Boolean)) {
    let i = 0, j = tok.length;
    while (i < j && LEAD.has(tok[i])) i++;
    while (j > i && TRAIL.has(tok[j - 1])) j--;
    // Python bỏ token không có chữ/số nào (vd '—', '...') — JS cũng phải bỏ.
    if (j > i && /[\p{L}\p{N}]/u.test(tok.slice(i, j))) out.push(tok.slice(i, j));
  }
  return out;
}
const isPunctOnlyCh = (c) => !/[\p{L}\p{N}]/u.test(c);
function feats(s) {
  const low = s.toLowerCase();
  return [
    /\d/.test(s) ? 1 : 0,
    [...low].some(isPunctOnlyCh) ? 1 : 0,
    s.length > 0 && s[0].toUpperCase() === s[0] && s[0].toLowerCase() !== s[0] &&
      s.slice(1) === low.slice(1) ? 1 : 0,
    s.length > 1 && s === s.toUpperCase() && s !== low ? 1 : 0,
  ];
}
function encode(seqs) {
  const T = Math.max(...seqs.map((s) => s.length), 1);
  const syll = new BigInt64Array(seqs.length * T);
  const chars = new BigInt64Array(seqs.length * T * MAX_CHARS);
  const cmask = new Float32Array(seqs.length * T * MAX_CHARS);
  const feat = new Float32Array(seqs.length * T * 4);
  const mask = new Float32Array(seqs.length * T);
  const offset = 1 + Object.keys(vocab.syll).length;
  seqs.forEach((seq, b) => seq.forEach((s, t) => {
    const low = s.normalize("NFC").toLowerCase();
    const base = b * T + t;
    syll[base] = BigInt(vocab.syll[low] ?? offset + hashBucket(low, vocab.hash_buckets));
    feat.set(feats(s), base * 4);
    mask[base] = 1;
    [...low].slice(0, MAX_CHARS).forEach((ch, j) => {
      chars[base * MAX_CHARS + j] = BigInt(vocab.chars[ch] ?? 0);
      cmask[base * MAX_CHARS + j] = 1;
    });
  }));
  return { syll, chars, cmask, feat, mask, T };
}
function applyCase(syl, c) {
  if (!syl) return syl;
  const chars = [...syl];  // code points, khớp Python str slicing cho BMP/precomposed
  if (c === "capital") return chars[0].toUpperCase() + chars.slice(1).join("").toLowerCase();
  if (c === "upper") return syl.toUpperCase();
  if (c === "capital_1") {
    const rest = chars.slice(1);
    return chars[0] + rest[0].toUpperCase() + rest.slice(1).join("").toLowerCase();
  }
  if (c === "upper_-1") return chars.slice(0, -1).join("").toUpperCase() + chars[chars.length - 1];
  return syl.toLowerCase();
}
// "YouTube", "mRNA": chữ hoa sau ký tự đầu và có chữ thường là cố ý, giữ nguyên bề mặt.
const hasInnerCapital = (s) => /^.+\p{Lu}/u.test(s) && /\p{Ll}/u.test(s);
function restoreFromLabels(sylls, pIds, cIds) {
  let inner = sylls.map(hasInnerCapital);
  const count = inner.filter(Boolean).length;
  const words = sylls.filter((s) => [...s].length > 1 && /\p{L}/u.test(s)).length;
  if (count > 1 && count * 2 > words) inner = inner.map(() => false);  // hoa/thường ngẫu nhiên
  return sylls.map((s, i) => {
    let word = inner[i] ? s : applyCase(s.toLowerCase(), CASES[cIds[i]]);
    // Hoa đầu văn bản + sau . ? ! là luật bắt buộc của contract (model học hoa nội tại);
    // trừ token giữ nguyên ở trên và số dính đơn vị ("50kg", "8h30", "1,5kg").
    const start = i === 0 || ".?!".includes(PUNCT[pIds[i - 1]]);
    if (start && !inner[i] && !/^\P{L}*\d\p{L}/u.test(s)) word = word.replace(/\p{L}/u, (c) => c.toUpperCase());
    return word + (PUNCT[pIds[i]] === "NONE" ? "" : PUNCT[pIds[i]]);
  }).join(" ");
}

// Cửa sổ như features.window_plan: một lượt tới 512 âm tiết; dài hơn thì cửa sổ
// 512 chồng 128 âm tiết ngữ cảnh mỗi phía, chỉ giữ nhãn ở phần giữa.
function windowPlan(n, win = 512, ctx = 128) {
  if (n <= win) return [[0, n, 0, n]];
  const plan = [];
  for (let s = 0; ; s += win - 2 * ctx) {
    const e = Math.min(s + win, n), lo = s === 0 ? 0 : ctx;
    if (e === n) { plan.push([s, e, lo, e - s]); return plan; }
    plan.push([s, e, lo, win - ctx]);
  }
}

async function restore(session, text) {
  // Mỗi cửa sổ chạy batch=1. Bản đầy đủ (protected spans, preserve/stream
  // modes) ở Python wrapper; ví dụ này tập trung vào neural inference.
  const sylls = capuSyllables(text);
  if (!sylls.length) return "";
  const pIds = [], cIds = [];
  for (const [start, end, lo, hi] of windowPlan(sylls.length)) {
    const { syll, chars, cmask, feat, mask, T } = encode([sylls.slice(start, end)]);
    const out = await session.run({
      syll_ids: new ort.Tensor("int64", syll, [1, T]),
      char_ids: new ort.Tensor("int64", chars, [1, T, MAX_CHARS]),
      char_mask: new ort.Tensor("float32", cmask, [1, T, MAX_CHARS]),
      feats: new ort.Tensor("float32", feat, [1, T, 4]),
      mask: new ort.Tensor("float32", mask, [1, T, 1]),
    });
    const P = out.punct_logits.data, C = out.case_logits.data;
    for (let t = lo; t < hi; t++) {
      let bp = 0, bc = 0;
      for (let k = 1; k < 6; k++) if (P[t * 6 + k] > P[t * 6 + bp]) bp = k;
      for (let k = 1; k < 5; k++) if (C[t * 5 + k] > C[t * 5 + bc]) bc = k;
      pIds.push(bp);
      cIds.push(bc);
    }
  }
  return restoreFromLabels(sylls, pIds, cIds);
}

// Mặc định: balanced INT8 (khuyên dùng). Đổi bản nén:
//   CUNCAPU_MODEL=cun-capu-lite.onnx node example.mjs
//   CUNCAPU_MODEL=cun-capu-max.onnx node example.mjs
const modelFile = process.env.CUNCAPU_MODEL ?? "cun-capu.onnx";
const session = await ort.InferenceSession.create(join(modelDir, modelFile));
for (const text of [
  "xin chào hôm nay bạn thế nào",
  "hà nội là thủ đô của việt nam",
  "bạn có khỏe không hôm nay",
  "xin chào tôi là nam rất vui được gặp bạn hôm nay chúng ta sẽ học về lịch sử việt nam",
]) {
  console.log(text, "->", await restore(session, text));
}
