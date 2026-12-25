// CunCAPU in plain JavaScript: the same output as Restorer.restore() of src/cuncapu (docs/ONNX_CONTRACT.md).
// Works with onnxruntime-node and onnxruntime-web; pass the ort module, a session and the parsed vocab.json.
import { hashBucket } from "./blake2b.mjs";

// Constants of this model version; they are fitted together with the weights.
const PUNCTUATED_MIN_MARGIN = 2.5, CASED_MIN_MARGIN = 3.0, LINE_END_NONE_BIAS = 1.75;
const WRAP_LOWER = [0.70, 0.27], WRAP_CASED = [0.50, -0.20], WRAP_SYLLABLES = 200, MIN_FILLERS = 3;

const WINDOW = 512, CONTEXT = 128, MAX_CHARS = 16;
const PUNCT = ["", ",", ".", ":", "?", "!"];
const LEAD = new Set('([{\u201c\u2018\u201e\u201a\u2039\u300c\u300e\u300a\u3010\u301d"\'`\u00ab');
const TRAIL = new Set('.,;:?!)]}%\u201d\u2019\u203a\u300d\u300f\u300b\u3011\u301e"\u00bb');
const FILLERS = new Set(["ờ", "ờm", "ừm", "uhm", "uhmm", "ừmm", "ờờ"]);
const NOT_FILLER_AFTER = new Set(["ậm", "ỡm", "ầm", "ù", "à"]);

// Character classes of Python's re and str (JavaScript's own \s, \w and \d differ).
const S = "\\t-\\r\\x1c-\\x20\\x85\\xa0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
const BLANK = S.replace("\\t-\\r", "\\t\\v-\\r"); // S without "\n"
const W = "\\p{L}\\p{N}_";
const re = (src, flags = "u") => new RegExp(src, flags);
const SPACE = re(`[${S}]`), SPACES = re(`[${S}]+`), TOKENS = re(`[^${S}]+`, "gu"), ALNUM = /[\p{L}\p{N}]/u, ALPHA = /\p{L}/u;
const UPPER = /\p{Uppercase}/u, LOWER = /\p{Lowercase}/u, NOT_UPPER = /[\p{Lowercase}\p{Lt}]/u;
const DIGIT = /[\p{Nd}²³¹⁰⁴-⁹₀-₉①-⑨⑴-⑼⒈-⒐⓪⓵-⓽⓿❶-❾➀-➈➊-➒]/u;
const PROTECTED = [/```.*?```/gsu, /`[^`\n]+`/gu, re(`https?://[^${S}<>"']+|www\\.[^${S}<>"']+`, "gu"),
  re(`(?<![${W}.+-])[${W}.+-]+@[${W}-]+(?:\\.[${W}-]+)+`, "gu"), /"[^"\n]+"/gu];
const NUMBERISH = re("^(?:\\p{Nd}{1,2}[/-]\\p{Nd}{1,2}(?:[/-]\\p{Nd}{2,4})?|\\p{Nd}{1,2}:\\p{Nd}{2}(?::\\p{Nd}{2})?"
  + `|v?\\p{Nd}+\\.\\p{Nd}+\\.\\p{Nd}+(?:[-+][${W}.-]+)?`
  + "|[+-]?(?:\\p{Nd}{1,3}(?:[.,]\\p{Nd}{3})+(?:[.,]\\p{Nd}+)?|\\p{Nd}+(?:[.,]\\p{Nd}+)?)(?:%|đ|₫)?)$", "iu");
const PATH = re(`^(?:~/|/|\\./|\\.\\./)?(?:[${W}.-]+/)+[${W}.-]+\\.[${W}]{1,6}$|^(?:~/|/)(?:[${W}.-]+/)*[${W}.-]+$`);
const DETACHED = re(`[${BLANK}]+([.,;:?!]+)(?![^${S}])`, "uy");
const NO_MARK_BEFORE = re(`[${BLANK}]+(?:\\(|[–—-](?![^${S}]))`, "uy");
const HAS_MARK = re(`[${W}][.,;:?!](?![^${S}])`);
const DIGIT_UNIT = /^[^\p{L}\p{Nl}\p{No}]*\p{Nd}[\p{L}\p{Nl}\p{No}]/u;
const QUOTES = /“[^”\n]+”|‘[^’\n]+’|"[^"\n]+"/gu;
const BREAK = re("((?<![^\\n])[ \\t]*```[^`\\n]*\\n(?:[^]*?\\n)?[ \\t]*```[^\\n]*"
  + "|(?<![^\\n])(?:[0-9]+[ \\t\\r]*\\n)?[ \\t]*[0-9:.,]+ --> [^\\n]*|\\n[ \\t\\r]*\\n)");
const LIST = re(`^[${S}]*(?:[-–—•*+·▪►✓>|#]|\\(?(?:\\p{Nd}{1,3}|[a-zđ]|[ivx]{1,4})[.)/][${S}]`
  + `|(?:bước|bài|chương|điều|phần|câu)[${S}]+\\p{Nd}+(?![${W}]))`, "iu");
const LINE_DONE = /[.?!:;…”"]$/u;

const len = (s) => [...s].length;
const isUpper = (s) => UPPER.test(s) && !NOT_UPPER.test(s); // str.isupper()
const rstrip = (s) => { let e = s.length; while (e && SPACE.test(s[e - 1])) e--; return s.slice(0, e); };
const lstrip = (s) => { let b = 0; while (b < s.length && SPACE.test(s[b])) b++; return s.slice(b); };
const isBlank = (s) => !rstrip(s);
const firstChar = (s) => [...s.slice(0, 2)][0] ?? "";
const words = (s) => s.split(SPACES).filter(Boolean).length;
const appendMark = (line, mark) => { const t = rstrip(line); return t + mark + line.slice(t.length); };

function applyCase(low, label) {
  const c = [...low], capital = (s) => s.length ? s[0].toUpperCase() + s.slice(1).join("").toLowerCase() : "";
  if (label === 1) return capital(c);
  if (label === 2) return low.toUpperCase();
  if (label === 3) return c[0] + capital(c.slice(1));
  if (label === 4) return c.slice(0, -1).join("").toUpperCase() + c.at(-1);
  return low;
}

function upperFirstAlpha(text) {
  const m = ALPHA.exec(text);
  if (!m) return text;
  const up = m[0].toUpperCase();
  return up.toLowerCase() === m[0].toLowerCase() ? text.slice(0, m.index) + up + text.slice(m.index + m[0].length) : text;
}

const hasInnerCapital = (core) => UPPER.test([...core].slice(1).join("")) && LOWER.test(core);

// "..." is a literal (JSON, code, a command) when it is ASCII or touches { } [ ] = or '":'.
function isLiteralQuote(text, a, b) {
  if (/^[\x00-\x7f]*$/.test(text.slice(a, b))) return true;
  while (a && SPACE.test(text[a - 1])) a--;
  while (b < text.length && SPACE.test(text[b])) b++;
  return (a > 0 && "{}[]=".includes(text[a - 1])) || (a > 1 && text.slice(a - 2, a) === '":')
    || (b < text.length && "{}[]=:".includes(text[b]));
}

function protectedSpans(text) {
  const found = [];
  PROTECTED.forEach((rx, prio) => {
    for (const m of text.matchAll(rx)) {
      const a = m.index, b = a + m[0].length;
      if (prio !== 4 || isLiteralQuote(text, a, b)) found.push([a, b, prio]);
    }
  });
  found.sort((x, y) => x[0] - y[0] || x[2] - y[2]);
  const out = [];
  for (const [a, b] of found) if (!out.length || a >= out.at(-1)[1]) out.push([a, b]);
  return out;
}

function syllableSpans(text, prot) {
  const out = [];
  let k = 0;
  for (const m of text.matchAll(TOKENS)) {
    const start = m.index;
    let i = start, b = start + m[0].length;
    while (i < b && LEAD.has(text[i])) i++;
    while (k < prot.length && prot[k][1] <= i) k++;
    if (k < prot.length) {
      if (prot[k][0] <= i) continue;
      b = Math.min(b, prot[k][0]);
    }
    let j = b;
    while (j > i && TRAIL.has(text[j - 1])) j--;
    const core = text.slice(i, j);
    if (!ALNUM.test(core)) continue;
    out.push({ core, coreStart: i, coreEnd: j, tokenStart: start, tokenEnd: b, verbatim: NUMBERISH.test(core) || PATH.test(core) });
  }
  return out;
}
const spansOf = (text) => syllableSpans(text, protectedSpans(text));

function feats(s) {
  const low = s.toLowerCase(), c = [...s];
  return [DIGIT.test(s) ? 1 : 0, [...low].some((ch) => !ALNUM.test(ch)) ? 1 : 0,
    c.length && UPPER.test(c[0]) && c.slice(1).join("") === [...low].slice(1).join("") ? 1 : 0, c.length > 1 && isUpper(s) ? 1 : 0];
}

function windowPlan(n) {
  if (n <= WINDOW) return [[0, n, 0, n]];
  const plan = [];
  for (let s = 0; ; s += WINDOW - 2 * CONTEXT) {
    const e = Math.min(s + WINDOW, n), lo = s === 0 ? 0 : CONTEXT;
    if (e === n) { plan.push([s, e, lo, e - s]); return plan; }
    plan.push([s, e, lo, WINDOW - CONTEXT]);
  }
}

// Lục bát (6/8), or lines that all have the same 4 to 8 syllables.
function isVerse(lines) {
  const n = lines.map(words);
  return n.length >= 4 && ((n.every((x) => x === n[0]) && n[0] >= 4 && n[0] <= 8)
    || (n[0] + n[1] === 14 && (n[0] === 6 || n[0] === 8) && n.every((x, k) => x === n[k % 2])));
}

const argmax = (a, o, n) => { let b = 0; for (let k = 1; k < n; k++) if (a[o + k] > a[o + b]) b = k; return b; };

export class Restorer {
  constructor(ort, session, vocab) {
    this.ort = ort;
    this.session = session;
    this.syll = new Map(Object.entries(vocab.syll));
    this.chars = new Map(Object.entries(vocab.chars));
    this.buckets = vocab.hash_buckets;
  }

  async run(sylls) {
    const T = sylls.length;
    const syll = new BigInt64Array(T), chars = new BigInt64Array(T * MAX_CHARS);
    const cmask = new Float32Array(T * MAX_CHARS), feat = new Float32Array(T * 4);
    sylls.forEach((s, t) => {
      const low = s.normalize("NFC").toLowerCase();
      syll[t] = BigInt(this.syll.get(low) ?? 1 + this.syll.size + hashBucket(low, this.buckets));
      feat.set(feats(s), t * 4);
      [...low].slice(0, MAX_CHARS).forEach((ch, j) => {
        chars[t * MAX_CHARS + j] = BigInt(this.chars.get(ch) ?? 0);
        cmask[t * MAX_CHARS + j] = 1;
      });
    });
    const { Tensor } = this.ort;
    const out = await this.session.run({
      syll_ids: new Tensor("int64", syll, [1, T]),
      char_ids: new Tensor("int64", chars, [1, T, MAX_CHARS]),
      char_mask: new Tensor("float32", cmask, [1, T, MAX_CHARS]),
      feats: new Tensor("float32", feat, [1, T, 4]),
      mask: new Tensor("float32", new Float32Array(T).fill(1), [1, T, 1]),
    });
    return [out.punct_logits.data, out.case_logits.data];
  }

  async predictWindows(sylls, minMargin, caseNow, endBias) {
    const pIds = [], cIds = [];
    if (!sylls.length) return [pIds, cIds];
    for (const [s, e, lo, hi] of windowPlan(sylls.length)) {
      const [P0, C] = await this.run(sylls.slice(s, e));
      const P = Float32Array.from(P0);
      if (e === sylls.length) P[(e - s - 1) * 6] += endBias;
      for (let t = lo; t < hi; t++) {
        const p = argmax(P, t * 6, 6), c = argmax(C, t * 5, 5), now = caseNow ? caseNow[s + t] : -1;
        pIds.push(minMargin > 0 && P[t * 6 + p] - P[t * 6] < minMargin ? 0 : p);
        cIds.push(now >= 0 && C[t * 5 + c] - C[t * 5 + now] < CASED_MIN_MARGIN ? now : c);
      }
    }
    return [pIds, cIds];
  }

  // With 3 or more hesitation sounds the model reads the line without them.
  async predictLabels(sylls, minMargin = 0, caseNow = null, endBias = 0) {
    const low = sylls.map((s) => s.toLowerCase());
    const kept = low.map((s, k) => !(k && FILLERS.has(s) && !NOT_FILLER_AFTER.has(low[k - 1])));
    const keep = [...kept.keys()].filter((k) => kept[k]);
    if (sylls.length - keep.length < MIN_FILLERS) return this.predictWindows(sylls, minMargin, caseNow, endBias);
    const [p, c] = await this.predictWindows(keep.map((k) => sylls[k]), minMargin, caseNow && keep.map((k) => caseNow[k]), endBias);
    const pIds = sylls.map(() => 0), cIds = sylls.map(() => 0);
    keep.forEach((k, a) => { pIds[k] = p[a]; cIds[k] = c[a]; });
    const last = keep.at(-1);
    for (let k = 1; k < last; k++) {
      if (!kept[k] && [2, 4, 5].includes(pIds[k - 1]) && kept[k - 1] && kept[k + 1]) pIds[k] = 1;
    }
    if (last < sylls.length - 1 && pIds[last]) { pIds[sylls.length - 1] = pIds[last]; pIds[last] = 1; }
    return [pIds, cIds];
  }

  // Are these lines one paragraph with soft line breaks? Cheap rules first, then the model at the line ends.
  async softWrapped(lines) {
    if (lines.length < 2 || isVerse(lines) || lines.slice(1).filter((l) => LIST.test(l)).length * 10 >= lines.length) return false;
    const openEnds = lines.slice(1).filter((_, i) => !LINE_DONE.test(rstrip(lines[i]))).map((l) => firstChar(lstrip(l)));
    if (!openEnds.length) return false;
    const cased = lines.some((l) => UPPER.test(l)) && lines.some((l) => l.toUpperCase() !== l);
    if (cased && openEnds.filter((ch) => LOWER.test(ch) || DIGIT.test(ch)).length * 2 < openEnds.length) return false;
    const cores = [];
    let ends = [];
    for (const line of lines) {
      const add = spansOf(line).map((sp) => sp.core);
      if (add.length && cores.length) ends.push(cores.length - 1);
      for (const core of add) cores.push(core);
      if (cores.length > WRAP_SYLLABLES) break;
    }
    const chunk = cores.slice(0, WRAP_SYLLABLES);
    ends = ends.filter((k) => k < chunk.length - 1);
    if (!ends.length) return false;
    const [P] = await this.run(chunk);
    const [centre, minimum] = cased ? WRAP_CASED : WRAP_LOWER;
    let sum = 0;
    for (const k of ends) {
      const row = P.slice(k * 6, k * 6 + 6), max = Math.max(...row), odds = Array.from(row, (x) => Math.exp(x - max));
      sum += odds[0] / odds.reduce((x, y) => x + y) - centre;
    }
    return sum >= minimum;
  }

  /** options: mode "restore" | "preserve" | "stream", capitalizeFirst, ensureFinalPeriod, joinLines (undefined = automatic). */
  async restore(text, { mode = "restore", capitalizeFirst = mode !== "stream", ensureFinalPeriod = false, joinLines } = {}) {
    if (!["restore", "preserve", "stream"].includes(mode)) throw new Error(`unknown mode: ${mode}`);
    if (mode === "stream") { ensureFinalPeriod = false; joinLines ??= false; }
    text = text.normalize("NFC");
    const blocks = text.split(BREAK), prose = blocks.filter((_, i) => i % 2 === 0);
    const several = prose.filter((b) => !isBlank(b)).length > 1;
    const done = prose.some((b) => HAS_MARK.test(b)) ? PUNCTUATED_MIN_MARGIN : 0;
    let out = "";
    for (let i = 0; i < blocks.length; i++) {
      const block = blocks[i];
      if (i % 2 || isBlank(block)) { out += block; continue; }
      const joined = joinLines ?? await this.softWrapped(block.replace(/^\n+|\n+$/g, "").split("\n"));
      const parts = joined ? [block] : block.split(/(\n)/);
      const endBias = several || parts.filter((p) => !isBlank(p)).length > 1 ? LINE_END_NONE_BIAS : 0;
      for (const p of parts) {
        out += isBlank(p) ? p : await this.restoreLine(p, mode, capitalizeFirst, ensureFinalPeriod,
          endBias + (endBias && isUpper(firstChar(lstrip(p))) ? done : 0));
      }
    }
    return out;
  }

  async restoreLine(line, mode, capitalizeFirst, ensureFinalPeriod, endBias) {
    const prot = protectedSpans(line), spans = syllableSpans(line, prot);
    if (!spans.length) return line;
    const hasMark = (s) => /[.,;:?!]/.test(s);
    const trails = spans.map((sp) => {
      DETACHED.lastIndex = sp.tokenEnd;
      return line.slice(sp.coreEnd, sp.tokenEnd) + (DETACHED.exec(line)?.[1] ?? "");
    });
    const cores = spans.map((sp) => sp.core), low = cores.map((c) => c.toLowerCase());
    const punctuated = trails.some(hasMark);
    const alpha = cores.filter((c) => ALPHA.test(c)).length;
    const capped = cores.filter((c, i) => ALPHA.test(c) && c !== low[i]).length;
    const caseNow = punctuated && capped > 0 && capped * 2 <= alpha
      ? cores.map((c, i) => [0, 1, 2, 3, 4].findIndex((lab) => applyCase(low[i], lab) === c)) : null;
    const [pIds, cIds] = await this.predictLabels(cores, punctuated ? PUNCTUATED_MIN_MARGIN : 0, caseNow, endBias);
    const isCaps = cores.map((c) => len(c) > 1 && isUpper(c)), caps = isCaps.filter(Boolean).length;
    const keepCaps = caps > 0 && caps * 2 <= alpha;
    let inner = cores.map(hasInnerCapital);
    const innerCount = inner.filter(Boolean).length;
    if (innerCount > 1 && innerCount * 2 > cores.filter((c) => len(c) > 1 && ALPHA.test(c)).length) inner = inner.map(() => false);
    const quotes = [...line.matchAll(QUOTES)].map((m) => [m.index, m.index + m[0].length]);
    const protectedStarts = new Set(prot.map(([a]) => a));
    const news = [], marks = [];
    let prevTerminal = false, deferred = "", q = 0, k = 0;
    spans.forEach((sp, i) => {
      const last = i === spans.length - 1;
      const keep = sp.verbatim || inner[i] || (mode !== "restore" && sp.core !== low[i]) || (keepCaps && isCaps[i]);
      let core = keep ? sp.core : applyCase(low[i], cIds[i]);
      if (!(sp.verbatim || inner[i] || DIGIT_UNIT.test(sp.core)) && (prevTerminal || (i === 0 && capitalizeFirst))) core = upperFirstAlpha(core);
      let mark = hasMark(trails[i]) ? "" : PUNCT[pIds[i]];
      NO_MARK_BEFORE.lastIndex = sp.tokenEnd;
      while (q < quotes.length && quotes[q][1] < sp.tokenEnd) q++;
      if (NO_MARK_BEFORE.test(line) || (q < quotes.length && quotes[q][0] < sp.tokenEnd)) mark = "";
      while (k < prot.length && prot[k][0] < sp.coreEnd) k++;
      if (mark && ".?!".includes(mark) && k < prot.length && prot[k][0] < (last ? line.length : spans[i + 1].tokenStart)) {
        deferred = mark;
        mark = "";
      }
      if (protectedStarts.has(sp.tokenEnd) || (mode === "stream" && last)) mark = "";
      news.push(core);
      marks.push(mark);
      prevTerminal = (mark && ".?!".includes(mark)) || /[.?!]/.test(trails[i]);
    });
    let out = "", pos = 0;
    spans.forEach((sp, i) => {
      out += line.slice(pos, sp.coreStart) + news[i];
      pos = sp.coreEnd;
      if (marks[i]) { out += line.slice(pos, sp.tokenEnd) + marks[i]; pos = sp.tokenEnd; }
    });
    out += line.slice(pos);
    if (deferred && mode === "restore" && !/[.,;:?!]$/.test(rstrip(out))) out = appendMark(out, deferred);
    if (ensureFinalPeriod && !/[.?!]$/.test(rstrip(out))) out = appendMark(out, ".");
    let from = 0;
    const intact = news.every((c, i) => c.toLowerCase() === low[i]) && prot.every(([a, b]) => {
      const at = out.indexOf(line.slice(a, b), from);
      from = at + b - a;
      return at >= 0;
    });
    if (intact) return out;
    const sp = spans[0]; // never return changed content: only the first letter
    return capitalizeFirst && !(sp.verbatim || inner[0] || DIGIT_UNIT.test(sp.core))
      ? line.slice(0, sp.coreStart) + upperFirstAlpha(sp.core) + line.slice(sp.coreEnd) : line;
  }
}
