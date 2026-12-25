//! CunCAPU in Rust: the same output as `Restorer` of the Python package (docs/ONNX_CONTRACT.md).
pub mod cli;
pub mod ffi;
#[cfg(feature = "python")]
mod python;
#[cfg(test)]
mod tests;
use cun_core::unicode::{is_alnum, is_digit, is_letter, is_space, isdigit, str_is_upper};
pub use cun_core::{Error, Isa, Result};
use cun_core::{Net, Scratch, Syllable};
use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::sync::{Arc, LazyLock};

// Constants of this model version; they are fitted together with the weights.
const PUNCTUATED_MIN_MARGIN: f32 = 2.5;
const CASED_MIN_MARGIN: f32 = 3.0;
/// A mark at the end of a line that is restored alone must beat "no mark" by this much more: headings, list items.
const LINE_END_NONE_BIAS: f32 = 2.25;
const MIN_FILLERS: usize = 3;

const WINDOW: usize = 2048;
const CONTEXT: usize = 128;
const MAX_CHARS: usize = 16;
pub const PUNCT_LABELS: [&str; 6] = ["NONE", ",", ".", ":", "?", "!"];
pub const CASE_LABELS: [&str; 5] = ["lower", "capital", "upper", "capital_1", "upper_-1"];
/// Line breaks are syllables of their own: a plain one, a blank line, one before a bullet, dash or number.
const BREAKS: [&str; 3] = ["\n", "\n\n", "\n-"];
const MODEL_NAMES: [&str; 7] = ["cun-capu.onnx", "cun-capu-q8.onnx", "capu.onnx", "model.int8.onnx", "model.onnx", "cun-capu-lite.onnx", "cun-capu-max.onnx"];
const LEAD: &str = "([{\u{201c}\u{2018}\u{201e}\u{201a}\u{2039}\u{300c}\u{300e}\u{300a}\u{3010}\u{301d}\"'`\u{ab}";
const TRAIL: &str = ".,;:?!)]}%\u{201d}\u{2019}\u{203a}\u{300d}\u{300f}\u{300b}\u{3011}\u{301e}\"\u{bb}";
const MARKS: &[char] = &['.', ',', ';', ':', '?', '!'];
const TERMINAL: &[char] = &['.', '?', '!'];
const FILLERS: [&str; 7] = ["ờ", "ờm", "ừm", "uhm", "uhmm", "ừmm", "ờờ"];
const NOT_FILLER_AFTER: [&str; 5] = ["ậm", "ỡm", "ầm", "ù", "à"];

/// In a pattern, %S is a whitespace character and %W a word character, as in Python's re (inside [...]).
fn re(p: &str) -> Regex { Regex::new(&p.replace("%S", r"\s\x1c-\x1f").replace("%W", r"\p{L}\p{N}_")).unwrap() }
macro_rules! patterns { ($($name:ident = $p:expr;)*) => { $(static $name: LazyLock<Regex> = LazyLock::new(|| re($p));)* } }
patterns! {
    FENCE = "(?s)```.*?```";
    INLINE_CODE = r"`[^`\n]+`";
    URL = r#"https?://[^%S<>"']+|www\.[^%S<>"']+"#;
    EMAIL = r"[%W.+-]+@[%W-]+(?:\.[%W-]+)+";
    QUOTED = r#""[^"\n]+""#;
    NUMBERISH = r"(?i)^(?:\p{Nd}{1,2}[/-]\p{Nd}{1,2}(?:[/-]\p{Nd}{2,4})?|\p{Nd}{1,2}:\p{Nd}{2}(?::\p{Nd}{2})?|v?\p{Nd}+\.\p{Nd}+\.\p{Nd}+(?:[-+][%W.-]+)?|[+-]?(?:\p{Nd}{1,3}(?:[.,]\p{Nd}{3})+(?:[.,]\p{Nd}+)?|\p{Nd}+(?:[.,]\p{Nd}+)?)(?:%|đ|₫)?)$";
    PATH = r"^(?:~/|/|\./|\.\./)?(?:[%W.-]+/)+[%W.-]+\.[%W]{1,6}$|^(?:~/|/)(?:[%W.-]+/)*[%W.-]+$";
    DIGIT_UNIT = r"^[^\p{L}\p{Nl}\p{No}]*\p{Nd}[\p{L}\p{Nl}\p{No}]";
    QUOTES = r#"“[^”\n]+”|‘[^’\n]+’|"[^"\n]+""#;
    HAS_MARK = r"[%W][.,;:?!](?:[%S]|$)";
    BREAK = r"(?m:^)[ \t]*```[^`\n]*\n(?:(?s:.*?)\n)?[ \t]*```[^\n]*|(?m:^)(?:[0-9]+[ \t\r]*\n)?[ \t]*[0-9:.,]+ --> [^\n]*|\n[ \t\r]*\n";
    BULLET = r"^[%S]*(?:[-–—•*+·▪►✓][%S]*|\(?(?:\p{Nd}{1,2}|[a-zđ])[.)][%S]+)[^%S]";
}

fn blank(s: &str) -> bool { s.chars().all(is_space) }
fn first(s: &str) -> &str { &s[..s.chars().next().map_or(0, char::len_utf8)] }
fn longer(s: &str) -> bool { s.chars().nth(1).is_some() }
fn upper(c: char) -> bool { c.is_uppercase() }
fn lower(c: char) -> bool { c.is_lowercase() }
fn ends_with(s: &str, any: &[char]) -> bool { s.trim_end_matches(is_space).ends_with(any) }
fn append_mark(line: &str, mark: &str) -> String {
    let t = line.trim_end_matches(is_space);
    format!("{t}{mark}{}", &line[t.len()..])
}
// shortcut: ß, ǆ and Greek letters with iota have a title case of their own that Python uses; matters for no Vietnamese text
fn capital(s: &str) -> String { first(s).to_uppercase() + &s[first(s).len()..].to_lowercase() }

fn apply_case(low: &str, label: usize) -> String {
    match label {
        1 => capital(low),
        2 => low.to_uppercase(),
        3 => first(low).to_string() + &capital(&low[first(low).len()..]),
        4 => {
            let last = low.char_indices().next_back().map_or(0, |(i, _)| i);
            low[..last].to_uppercase() + &low[last..]
        }
        _ => low.to_string(),
    }
}

fn upper_first_alpha(text: &str) -> String {
    let Some((at, c)) = text.char_indices().find(|x| is_letter(x.1)) else { return text.to_string() };
    let up: String = c.to_uppercase().collect();
    if !up.chars().flat_map(char::to_lowercase).eq(c.to_lowercase()) { return text.to_string(); }
    format!("{}{up}{}", &text[..at], &text[at + c.len_utf8()..])
}

/// YouTube, iPhone, mRNA
fn has_inner_capital(core: &str) -> bool { core.chars().skip(1).any(upper) && core.chars().any(lower) }
fn has_digit(core: &str) -> bool { core.chars().any(is_digit) }
/// 50kg, 8h30, 10-15kg
fn has_unit(core: &str) -> bool { has_digit(core) && DIGIT_UNIT.is_match(core) }

/// After the token: whitespace without a line break. Returns the rest of the line behind it.
fn after_blank(rest: &str) -> Option<&str> {
    let r = rest.trim_start_matches(|c| c != '\n' && is_space(c));
    (r.len() < rest.len()).then_some(r)
}
fn at_gap(s: &str) -> bool { s.chars().next().is_none_or(is_space) }
/// Detached marks: "đẹp . tôi".
fn detached(rest: &str) -> &str {
    let Some(r) = after_blank(rest) else { return "" };
    let end = r.len() - r.trim_start_matches(MARKS).len();
    if at_gap(&r[end..]) { &r[..end] } else { "" }
}
/// No mark before "(" and before a dash that stands alone.
fn no_mark_before(rest: &str) -> bool {
    after_blank(rest).is_some_and(|r| r.starts_with('(') || r.strip_prefix(['–', '—', '-']).is_some_and(at_gap))
}

/// "..." is a literal (JSON, code, a command) when it is ASCII or touches { } [ ] = or '":'.
fn is_literal_quote(text: &str, a: usize, b: usize) -> bool {
    let (before, after) = (text[..a].trim_end_matches(is_space), text[b..].trim_start_matches(is_space));
    text[a..b].is_ascii() || before.ends_with(['{', '}', '[', ']', '=']) || before.ends_with("\":")
        || after.starts_with(['{', '}', '[', ']', '=', ':'])
}

fn protected_spans(text: &str) -> Vec<(usize, usize)> {
    let mut found: Vec<(usize, usize, usize)> = Vec::new();
    for (prio, rx) in [&FENCE, &INLINE_CODE, &URL].into_iter().enumerate() {
        found.extend(rx.find_iter(text).map(|m| (m.start(), prio, m.end())));
    }
    let mut at = 0;
    while let Some(m) = EMAIL.find_at(text, at) {
        // the address must not start inside a run of address characters
        if text[..m.start()].chars().next_back().is_some_and(|c| ".+-_".contains(c) || is_alnum(c)) {
            at = m.start() + m.as_str().find('@').unwrap() + 1;
        } else {
            found.push((m.start(), 3, m.end()));
            at = m.end();
        }
    }
    found.extend(QUOTED.find_iter(text).filter(|m| is_literal_quote(text, m.start(), m.end())).map(|m| (m.start(), 4, m.end())));
    found.sort_unstable();
    let mut out: Vec<(usize, usize)> = Vec::new();
    for (a, _, b) in found {
        if out.last().is_none_or(|l| a >= l.1) { out.push((a, b)); }
    }
    out
}

struct Span<'t> { core: &'t str, core_start: usize, core_end: usize, token_start: usize, token_end: usize, verbatim: bool }

fn syllable_spans<'t>(text: &'t str, prot: &[(usize, usize)]) -> Vec<Span<'t>> {
    let (mut out, mut k, mut to) = (Vec::new(), 0, 0);
    while let Some(skip) = text[to..].find(|c| !is_space(c)) {
        let start = to + skip;
        to = text[start..].find(is_space).map_or(text.len(), |n| start + n);
        let i = to - text[start..to].trim_start_matches(|c| LEAD.contains(c)).len();
        let mut b = to;
        while k < prot.len() && prot[k].1 <= i { k += 1; }
        if k < prot.len() {
            if prot[k].0 <= i { continue; }
            b = b.min(prot[k].0);
        }
        let core = text[i..b].trim_end_matches(|c| TRAIL.contains(c));
        if !core.chars().any(is_alnum) { continue; }
        let verbatim = has_digit(core) && NUMBERISH.is_match(core) || core.contains('/') && PATH.is_match(core);
        out.push(Span { core, core_start: i, core_end: i + core.len(), token_start: start, token_end: b, verbatim });
    }
    out
}

/// A line and what is known about it before the model has read it.
struct Line<'t> {
    text: &'t str,
    /// Its place in the text, and in the syllables that the model reads.
    start: usize,
    at: usize,
    end_bias: f32,
    prot: Vec<(usize, usize)>,
    spans: Vec<Span<'t>>,
    low: Vec<String>,
    /// What stands behind each core, detached marks included.
    trails: Vec<String>,
    /// Cores with a mark behind them, with letters, of these with capitals, with 2 letters or more, all in capitals.
    marks: usize,
    letters: usize,
    capped: usize,
    words: usize,
    caps: usize,
    inner: Vec<bool>,
    punctuated: bool,
    keep_caps: bool,
    case_now: Vec<Option<usize>>,
}

impl<'t> Line<'t> {
    fn new(text: &'t str, start: usize) -> Self {
        let prot = protected_spans(text);
        let spans = syllable_spans(text, &prot);
        let low: Vec<String> = spans.iter().map(|sp| sp.core.to_lowercase()).collect();
        let trails: Vec<String> = spans.iter().map(|sp| text[sp.core_end..sp.token_end].to_string() + detached(&text[sp.token_end..])).collect();
        let letters: Vec<usize> = (0..spans.len()).filter(|i| spans[*i].core.chars().any(is_letter)).collect();
        Line {
            text, start, at: 0, end_bias: 0.0,
            marks: trails.iter().filter(|t| t.contains(MARKS)).count(),
            letters: letters.len(),
            capped: letters.iter().filter(|i| spans[**i].core != low[**i]).count(),
            words: letters.iter().filter(|i| longer(spans[**i].core)).count(),
            caps: spans.iter().filter(|sp| longer(sp.core) && str_is_upper(sp.core)).count(),
            inner: spans.iter().map(|sp| has_inner_capital(sp.core)).collect(),
            punctuated: false, keep_caps: false, case_now: vec![None; spans.len()],
            prot, spans, low, trails,
        }
    }

    /// Lines written by one hand, with marks and capitals all over: what holds for them together holds for each.
    /// Otherwise every line speaks for itself.
    fn share(group: &mut [Line]) {
        let sum = |f: fn(&Line) -> usize| group.iter().map(f).sum::<usize>();
        let (n, marks, letters, capped) = (sum(|l| l.spans.len()), sum(|l| l.marks), sum(|l| l.letters), sum(|l| l.capped));
        let (caps, words, inner) = (sum(|l| l.caps), sum(|l| l.words), sum(|l| l.inner.iter().filter(|x| **x).count()));
        if group.len() > 1 && (marks * 30 < n || capped == 0) { return group.chunks_mut(1).for_each(Line::share); }
        for ln in group {
            ln.punctuated = marks > 0;
            // marks, and capitals on some words (at most half): the writer chose upper and lower case on purpose
            if ln.punctuated && capped > 0 && capped * 2 <= letters {
                ln.case_now = (0..ln.spans.len()).map(|i| (0..5).find(|lab| apply_case(&ln.low[i], *lab) == ln.spans[i].core)).collect();
            }
            // on a line that is not mostly capitals, a word in capitals is one on purpose
            ln.keep_caps = caps > 0 && caps * 2 <= letters;
            // YouTube, iPhone stay, except in random case: more than half of the words (and two or more) look so
            if inner > 1 && inner * 2 > words { ln.inner.fill(false); }
        }
    }
}

fn break_syllable(gap: &str, line: &str) -> &'static str {
    BREAKS[if BULLET.is_match(line) { 2 } else { usize::from(gap.matches('\n').count() > 1) }]
}

fn argmax(row: &[f32]) -> usize { row.iter().enumerate().fold(0, |b, (i, v)| if *v > row[b] { i } else { b }) }

#[derive(Default, Clone, Copy, Debug)]
pub struct Options {
    pub mode: Mode,
    /// Capital letter at the start; None: yes, except in stream mode.
    pub capitalize_first: Option<bool>,
    /// A line that ends without . ? ! gets a "."; not in stream mode.
    pub ensure_final_period: bool,
    /// Some(true): a line break is a space. Some(false): every line alone. None: the model sees the line breaks and
    /// decides (stream mode and models that do not know line breaks: every line alone).
    pub join_lines: Option<bool>,
}

/// Preserve: only adds marks and capitals, never lowers a letter. Stream: as Preserve for a piece that may start and
/// end inside a sentence: no mark at the end.
#[derive(Default, Clone, Copy, Debug, PartialEq)]
pub enum Mode { #[default] Restore, Preserve, Stream }

impl std::str::FromStr for Mode {
    type Err = Error;
    fn from_str(s: &str) -> Result<Mode> {
        match s { "restore" => Ok(Mode::Restore), "preserve" => Ok(Mode::Preserve), "stream" => Ok(Mode::Stream), _ => Err(Error(format!("unknown mode {s:?} (restore, preserve, stream)"))) }
    }
}

/// A syllable in lowercase with the raw labels of the model, of PUNCT_LABELS and CASE_LABELS.
#[derive(Clone, Debug, PartialEq)]
pub struct TaggedSyllable { pub syllable: String, pub punct: &'static str, pub case: &'static str }

pub struct ModelInfo { pub model_path: PathBuf, pub bytes: usize, pub sha256: String, pub vocab_size: usize, pub hash_buckets: u64, pub isa: Isa }

#[derive(serde::Deserialize)]
struct Vocab { syll: HashMap<String, usize>, chars: HashMap<char, usize>, hash_buckets: u64 }

/// `breaks`: the vocabulary has the line breaks.
struct Model { net: Net, path: PathBuf, syll: HashMap<String, usize>, chars: HashMap<char, usize>, buckets: u64, breaks: bool }

impl Model {
    fn encode(&self, s: &str) -> Syllable {
        let low = s.to_lowercase();
        let title = first(s).chars().any(upper) && s[first(s).len()..] == low[first(&low).len()..];
        Syllable {
            id: self.syll.get(&low).copied().unwrap_or_else(|| cun_core::hash_id(&low, self.syll.len(), self.buckets)),
            chars: low.chars().take(MAX_CHARS).map(|c| self.chars.get(&c).copied().unwrap_or(0)).collect(),
            feats: [s.chars().any(isdigit), !low.chars().all(is_alnum), title, longer(s) && str_is_upper(s)].map(|x| f32::from(u8::from(x))).to_vec(),
        }
    }
}

/// `clone()` shares the model and gives another thread its own working memory.
pub struct Restorer { model: Arc<Model>, scratch: Scratch }

impl Clone for Restorer { fn clone(&self) -> Self { Restorer { model: self.model.clone(), scratch: Scratch::default() } } }

/// The model of a file or folder: an .onnx file with vocab.json beside it.
fn model_in(place: &Path) -> Option<PathBuf> {
    let file = |p: PathBuf| (p.is_file() && p.with_file_name("vocab.json").is_file()).then_some(p);
    if place.is_dir() { MODEL_NAMES.iter().find_map(|n| file(place.join(n))) } else { file(place.into()).filter(|p| p.extension().is_some_and(|e| e == "onnx")) }
}

/// The .onnx file to use: `model_dir` or `model_path` if one is given (another model never takes their place), else
/// $CUNCAPU_MODEL_DIR, $CUNCAPU_MODEL_PATH, `bundled` (default: `models` beside the program), ./models/cuncapu, ./models.
pub fn find_model(model_path: Option<&Path>, model_dir: Option<&Path>, bundled: Option<&Path>) -> Result<PathBuf> {
    cun_core::find_model(&[model_dir, model_path], "cuncapu", bundled, model_in)
        .ok_or_else(|| Error("no CunCAPU model (cun-capu.onnx with vocab.json beside it): give its file or folder, or set CUNCAPU_MODEL_DIR".into()))
}

impl Restorer {
    /// `path`: an .onnx file with vocab.json beside it, or their folder. See `find_model`.
    pub fn load(path: impl AsRef<Path>) -> Result<Self> { Self::load_for(path, Isa::detect()) }

    pub fn load_for(path: impl AsRef<Path>, isa: Isa) -> Result<Self> {
        let onnx = find_model(Some(path.as_ref()), None, None)?;
        let mut new = Self::from_bytes(&cun_core::read(&onnx)?, &cun_core::read(&onnx.with_file_name("vocab.json"))?, isa)?;
        if let Some(model) = Arc::get_mut(&mut new.model) { model.path = onnx; }
        Ok(new)
    }

    pub fn from_bytes(onnx: &[u8], vocab: &[u8], isa: Isa) -> Result<Self> {
        let Vocab { syll, chars, hash_buckets } = serde_json::from_slice(vocab).map_err(|e| Error(format!("vocab.json: not a CunCAPU vocabulary: {e}")))?;
        if hash_buckets == 0 { return Err(Error("vocab.json: hash_buckets is 0".into())); }
        let breaks = BREAKS.iter().all(|b| syll.contains_key(*b));
        let model = Model { net: Net::load_for(onnx, isa)?, path: PathBuf::new(), syll, chars, buckets: hash_buckets, breaks };
        Ok(Restorer { model: Arc::new(model), scratch: Scratch::default() })
    }

    /// About the file that `load` read.
    pub fn model_info(&self) -> Result<ModelInfo> {
        let m = &self.model;
        let (bytes, sha256) = cun_core::size_and_sha256(&m.path)?;
        Ok(ModelInfo { model_path: m.path.clone(), bytes, sha256, vocab_size: m.syll.len(), hash_buckets: m.buckets, isa: m.net.isa() })
    }

    /// Labels of the model, in windows of WINDOW syllables that share CONTEXT on both sides. `margin`: a mark must beat
    /// "no mark" by this much; `case_now`: the present case, a new one must beat it by CASED_MIN_MARGIN.
    fn predict_windows(&mut self, sylls: &[&str], margin: &[f32], case_now: &[Option<usize>], end_bias: f32) -> Result<(Vec<usize>, Vec<usize>)> {
        let (n, mut p_ids, mut c_ids, mut s) = (sylls.len(), Vec::new(), Vec::new(), 0);
        let model = &self.model;
        while n > 0 {
            let e = (s + WINDOW).min(n);
            let (lo, hi) = (if s == 0 { 0 } else { CONTEXT }, if e == n { e - s } else { WINDOW - CONTEXT });
            let [p, c] = model.net.run(&mut self.scratch, &sylls[s..e], &|s| model.encode(s))? else { return Err(Error("this is not a CunCAPU model".into())) };
            if p.len() != (e - s) * 6 || c.len() != (e - s) * 5 { return Err(Error("this is not a CunCAPU model".into())); }
            #[cfg(test)]
            let (p, c) = tests::labels(&sylls[s..e], p, c);
            for t in lo..hi {
                let mut pr: [f32; 6] = std::array::from_fn(|k| p[t * 6 + k]);
                if s + t + 1 == n { pr[0] += end_bias; }
                let (cr, pb) = (&c[t * 5..t * 5 + 5], argmax(&pr));
                let cb = argmax(cr);
                p_ids.push(if pr[pb] - pr[0] < margin[s + t] { 0 } else { pb });
                c_ids.push(case_now[s + t].filter(|now| cr[cb] - cr[*now] < CASED_MIN_MARGIN).unwrap_or(cb));
            }
            if e == n { break; }
            s += WINDOW - 2 * CONTEXT;
        }
        Ok((p_ids, c_ids))
    }

    /// With 3 or more hesitation sounds the model reads the text without them.
    fn predict_labels(&mut self, sylls: &[&str], margin: &[f32], case_now: &[Option<usize>], end_bias: f32) -> Result<(Vec<usize>, Vec<usize>)> {
        let n = sylls.len();
        let filler = |s: &str| s.chars().count() <= 4 && FILLERS.contains(&s.to_lowercase().as_str());
        let kept: Vec<bool> = (0..n).map(|k| !(k > 0 && filler(sylls[k]) && !NOT_FILLER_AFTER.contains(&sylls[k - 1].to_lowercase().as_str()))).collect();
        let keep: Vec<usize> = (0..n).filter(|k| kept[*k]).collect();
        if n - keep.len() < MIN_FILLERS { return self.predict_windows(sylls, margin, case_now, end_bias); }
        let read: Vec<&str> = keep.iter().map(|k| sylls[*k]).collect();
        let (margin, now): (Vec<f32>, Vec<Option<usize>>) = keep.iter().map(|k| (margin[*k], case_now[*k])).unzip();
        let (p, c) = self.predict_windows(&read, &margin, &now, end_bias)?;
        let (mut p_ids, mut c_ids, last) = (vec![0; n], vec![0; n], keep[keep.len() - 1]);
        for (a, k) in keep.iter().enumerate() { (p_ids[*k], c_ids[*k]) = (p[a], c[a]); }
        for k in 1..last {
            if !kept[k] && matches!(p_ids[k - 1], 2 | 4 | 5) && kept[k - 1] && kept[k + 1] { p_ids[k] = 1; } // "… . Ừm, tôi …"
        }
        if last < n - 1 && p_ids[last] != 0 { (p_ids[n - 1], p_ids[last]) = (p_ids[last], 1); }
        Ok((p_ids, c_ids))
    }

    /// The labels of the model for every syllable outside of code, URLs and e-mail addresses.
    pub fn tag(&mut self, text: &str) -> Result<Vec<TaggedSyllable>> {
        let text = cun_core::unicode::nfc(text);
        let spans = syllable_spans(&text, &protected_spans(&text));
        let (mut seq, mut at, mut end) = (vec![], vec![], None);
        for sp in &spans {
            let gap = end.map_or("", |end| &text[end..sp.token_start]);
            if let (true, Some(k)) = (self.model.breaks, gap.rfind('\n')) {
                let line = &text[sp.token_start - gap.len() + k + 1..];
                seq.push(break_syllable(gap, line.split('\n').next().unwrap_or("")));
            }
            at.push(seq.len());
            seq.push(sp.core);
            end = Some(sp.token_end);
        }
        let (p, c) = self.predict_labels(&seq, &vec![0.0; seq.len()], &vec![None; seq.len()], 0.0)?;
        Ok(spans.iter().zip(at).map(|(sp, k)| TaggedSyllable { syllable: sp.core.to_lowercase(), punct: PUNCT_LABELS[p[k]], case: CASE_LABELS[c[k]] }).collect())
    }

    /// Every text on its own, on `threads` threads (0: all of the processor); the results have the order of the texts.
    pub fn restore_batch<T: AsRef<str> + Sync>(&self, texts: &[T], opt: &Options, threads: usize) -> Result<Vec<String>> {
        cun_core::text::parallel(texts.len(), threads, || self.clone(), |own, k| own.restore(texts[k].as_ref(), opt))
    }

    /// Adds marks and capitals to the text. Nothing else changes: all other characters are copied (NFC form).
    pub fn restore(&mut self, text: &str, opt: &Options) -> Result<String> {
        let text = cun_core::unicode::nfc(text);
        let (mut blocks, mut pos) = (Vec::new(), 0); // prose; code, subtitle time lines and blank lines between them are copied
        for (from, to) in BREAK.find_iter(&text).map(|m| (m.start(), m.end())).chain([(text.len(), text.len())]) {
            if !blank(&text[pos..from]) { blocks.push((pos, &text[pos..from])); }
            pos = to;
        }
        let at_once = opt.join_lines.is_none() && opt.mode != Mode::Stream && self.model.breaks;
        let marked = !at_once && blocks.iter().any(|b| HAS_MARK.is_match(b.1));
        let mut lines: Vec<Line> = Vec::new();
        for (at, block) in &blocks {
            let mut parts = vec![];
            let mut at = *at;
            for part in block.split(|c| c == '\n' && opt.join_lines != Some(true)) {
                if !blank(part) { parts.push((at, part)); }
                at += part.len() + 1;
            }
            let alone = at_once || blocks.len() == 1 && parts.len() == 1;
            lines.extend(parts.into_iter().map(|(at, part)| Line::new(part, at)).filter(|ln| !ln.spans.is_empty()).map(|mut ln| {
                // in text that has marks, a line with a capital and without a mark was left so on purpose
                let left = marked && ln.text.trim_start_matches(is_space).starts_with(upper);
                if !alone { ln.end_bias = LINE_END_NONE_BIAS + if left { PUNCTUATED_MIN_MARGIN } else { 0.0 }; }
                ln
            }));
        }
        let (mut out, mut pos) = (String::with_capacity(text.len() + text.len() / 16), 0);
        let size = if at_once { lines.len().max(1) } else { 1 };
        for run in lines.chunks_mut(size) {
            for (ln, new) in self.restore_lines(&text, run, opt)? {
                out += &text[pos..ln.0];
                out += &new;
                pos = ln.1;
            }
        }
        out += &text[pos..];
        Ok(out)
    }

    /// One reading of the model over these lines, with the breaks between them as syllables; then the rules line by line.
    /// Returns ((start, end), new text) of the lines.
    fn restore_lines(&mut self, text: &str, lines: &mut [Line], opt: &Options) -> Result<Vec<((usize, usize), String)>> {
        let gap = |a: &Line, b: &Line| &text[a.start + a.text.len()..b.start];
        let mut from = 0;
        for k in 1..=lines.len() {
            // lines without a blank line between them share what is known about the writer
            if k == lines.len() || gap(&lines[k - 1], &lines[k]).matches('\n').count() > 1 { Line::share(&mut lines[from..k]); from = k; }
        }
        let (mut seq, mut margin, mut case_now): (Vec<&str>, Vec<f32>, Vec<Option<usize>>) = (vec![], vec![], vec![]);
        for k in 0..lines.len() {
            if k > 0 {
                let gap = gap(&lines[k - 1], &lines[k]);
                seq.push(if gap.contains("-->") { BREAKS[0] } else { break_syllable(gap, lines[k].text) });
                margin.push(0.0);
                case_now.push(None);
            }
            let ln = &mut lines[k];
            ln.at = seq.len();
            seq.extend(ln.spans.iter().map(|sp| sp.core));
            margin.resize(seq.len(), if ln.punctuated { PUNCTUATED_MIN_MARGIN } else { 0.0 });
            case_now.extend(&ln.case_now);
        }
        let (p, c) = self.predict_labels(&seq, &margin, &case_now, lines[0].end_bias)?;
        let mut begins = opt.capitalize_first.unwrap_or(opt.mode != Mode::Stream);
        let mut out = vec![];
        for (k, ln) in lines.iter().enumerate() {
            let to = ln.at + ln.spans.len();
            // a sentence that runs on into the next line gets no "."
            let period = opt.ensure_final_period && opt.mode != Mode::Stream && lines.get(k + 1).is_none_or(|next| c[next.at] != 0);
            let (new, ended) = edit_line(ln, &p[ln.at..to], &c[ln.at..to], opt.mode, begins, period);
            out.push(((ln.start, ln.start + ln.text.len()), new));
            begins = ended;
        }
        Ok(out)
    }
}

/// The new line, and whether a sentence ends with it.
fn edit_line(ln: &Line, p_ids: &[usize], c_ids: &[usize], mode: Mode, capitalize_first: bool, ensure_final_period: bool) -> (String, bool) {
    let Line { text: line, prot, spans, low, trails, inner, .. } = ln;
    let quotes: Vec<(usize, usize)> = QUOTES.find_iter(line).map(|m| (m.start(), m.end())).collect();
    let protected_starts: HashSet<usize> = prot.iter().map(|p| p.0).collect();
    let (mut out, mut deferred, mut prev_terminal, mut intact) = (String::with_capacity(line.len() + line.len() / 16), "", false, true);
    let (mut pos, mut q, mut k) = (0, 0, 0);
    for (i, sp) in spans.iter().enumerate() {
        let last = i == spans.len() - 1;
        let keep = sp.verbatim || inner[i] || mode != Mode::Restore && sp.core != low[i] || ln.keep_caps && longer(sp.core) && str_is_upper(sp.core);
        let mut core = if keep { sp.core.to_string() } else { apply_case(&low[i], c_ids[i]) };
        if (prev_terminal || i == 0 && capitalize_first) && !(sp.verbatim || inner[i] || has_unit(sp.core)) { core = upper_first_alpha(&core); }
        let mut mark = if p_ids[i] == 0 || trails[i].contains(MARKS) { "" } else { PUNCT_LABELS[p_ids[i]] };
        while q < quotes.len() && quotes[q].1 < sp.token_end { q += 1; }
        // no new mark inside quotation marks
        if no_mark_before(&line[sp.token_end..]) || q < quotes.len() && quotes[q].0 < sp.token_end { mark = ""; }
        while k < prot.len() && prot[k].0 < sp.core_end { k += 1; }
        if mark.contains(TERMINAL) && k < prot.len() && prot[k].0 < spans.get(i + 1).map_or(line.len(), |s| s.token_start) {
            (deferred, mark) = (mark, ""); // it goes behind the URL or code
        }
        if protected_starts.contains(&sp.token_end) || mode == Mode::Stream && last { mark = ""; }
        prev_terminal = mark.contains(TERMINAL) || trails[i].contains(TERMINAL);
        intact &= core == sp.core || core.to_lowercase() == low[i];
        out += &line[pos..sp.core_start];
        out += &core;
        pos = sp.core_end;
        if !mark.is_empty() {
            out += &line[pos..sp.token_end];
            out += mark;
            pos = sp.token_end;
        }
    }
    out += &line[pos..];
    if !deferred.is_empty() && mode == Mode::Restore && !ends_with(&out, MARKS) { out = append_mark(&out, deferred); }
    if ensure_final_period && !ends_with(&out, TERMINAL) { out = append_mark(&out, "."); }
    let mut from = 0;
    for (a, b) in prot {
        match out[from..].find(&line[*a..*b]) {
            Some(at) => from += at + b - a,
            None => { intact = false; break; }
        }
    }
    if intact {
        let ended = prev_terminal || ends_with(&out, TERMINAL);
        return (out, ended);
    }
    let sp = &spans[0]; // never return changed content: only the first letter
    if !capitalize_first || sp.verbatim || inner[0] || has_unit(sp.core) { return (line.to_string(), prev_terminal); }
    (format!("{}{}{}", &line[..sp.core_start], upper_first_alpha(sp.core), &line[sp.core_end..]), prev_terminal)
}
