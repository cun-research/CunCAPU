// CunCAPU in Rust: the same output as Restorer.restore() of src/cuncapu (docs/ONNX_CONTRACT.md).
use blake2::{digest::{Update, VariableOutput}, Blake2bVar};
use ort::{session::Session, value::Tensor};
use regex::Regex;
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use std::sync::LazyLock;
use unicode_normalization::UnicodeNormalization;

// Constants of this model version; they are fitted together with the weights.
const PUNCTUATED_MIN_MARGIN: f32 = 2.5;
const CASED_MIN_MARGIN: f32 = 3.0;
const LINE_END_NONE_BIAS: f32 = 1.75;
const WRAP_LOWER: (f64, f64) = (0.70, 0.27);
const WRAP_CASED: (f64, f64) = (0.50, -0.20);
const WRAP_SYLLABLES: usize = 200;
const MIN_FILLERS: usize = 3;

const WINDOW: usize = 512;
const CONTEXT: usize = 128;
const MAX_CHARS: usize = 16;
const PUNCT: [&str; 6] = ["", ",", ".", ":", "?", "!"];
const LEAD: &str = "([{\u{201c}\u{2018}\u{201e}\u{201a}\u{2039}\u{300c}\u{300e}\u{300a}\u{3010}\u{301d}\"'`\u{ab}";
const TRAIL: &str = ".,;:?!)]}%\u{201d}\u{2019}\u{203a}\u{300d}\u{300f}\u{300b}\u{3011}\u{301e}\"\u{bb}";
const MARKS: &[char] = &['.', ',', ';', ':', '?', '!'];
const TERMINAL: &[char] = &['.', '?', '!'];
const LINE_DONE: &[char] = &['.', '?', '!', ':', ';', '…', '”', '"'];
const FILLERS: [&str; 7] = ["ờ", "ờm", "ừm", "uhm", "uhmm", "ừmm", "ờờ"];
const NOT_FILLER_AFTER: [&str; 5] = ["ậm", "ỡm", "ầm", "ù", "à"];

/// Whitespace of Python's str; char::is_whitespace has no U+001C..U+001F.
fn is_space(c: char) -> bool { c.is_whitespace() || ('\x1c'..='\x1f').contains(&c) }

/// In a pattern, %S is a whitespace character and %W a word character, as in Python's re (inside [...]).
fn re(p: &str) -> Regex { Regex::new(&p.replace("%S", r"\s\x1c-\x1f").replace("%W", r"\p{L}\p{N}_")).unwrap() }
macro_rules! patterns { ($($name:ident = $p:expr;)*) => { $(static $name: LazyLock<Regex> = LazyLock::new(|| re($p));)* } }
patterns! {
    TOKEN = "[^%S]+";
    ALNUM = r"[\p{L}\p{N}]";
    NON_ALNUM = r"[^\p{L}\p{N}]";
    ALPHA = r"\p{L}";
    UPPER = r"\p{Uppercase}";
    LOWER = r"\p{Lowercase}";
    NOT_UPPER = r"[\p{Lowercase}\p{Lt}]";
    DIGIT = r"[\p{Nd}²³¹⁰⁴-⁹₀-₉①-⑨⑴-⑼⒈-⒐⓪⓵-⓽⓿❶-❾➀-➈➊-➒]";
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
    LIST = r"(?i)^[%S]*(?:[-–—•*+·▪►✓>|#]|\(?(?:\p{Nd}{1,3}|[a-zđ]|[ivx]{1,4})[.)/][%S]|(?:bước|bài|chương|điều|phần|câu)[%S]+\p{Nd}+(?:[^%W]|$))";
}

fn blank(s: &str) -> bool { s.chars().all(is_space) }
fn first(s: &str) -> &str { &s[..s.chars().next().map_or(0, char::len_utf8)] }
fn longer(s: &str) -> bool { s.chars().nth(1).is_some() }
fn is_upper(s: &str) -> bool { UPPER.is_match(s) && !NOT_UPPER.is_match(s) } // str.isupper()
fn ends_with(s: &str, any: &[char]) -> bool { s.trim_end_matches(is_space).ends_with(any) }
fn append_mark(line: &str, mark: &str) -> String {
    let t = line.trim_end_matches(is_space);
    format!("{t}{mark}{}", &line[t.len()..])
}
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
    let Some(m) = ALPHA.find(text) else { return text.to_string() };
    let up = m.as_str().to_uppercase();
    if up.to_lowercase() != m.as_str().to_lowercase() { return text.to_string(); }
    format!("{}{up}{}", &text[..m.start()], &text[m.end()..])
}

fn has_inner_capital(core: &str) -> bool { UPPER.is_match(&core[first(core).len()..]) && LOWER.is_match(core) }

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
        if text[..m.start()].chars().next_back().is_some_and(|c| ".+-_".contains(c) || ALNUM.is_match(c.encode_utf8(&mut [0; 4]))) {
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

struct Span { core: String, core_start: usize, core_end: usize, token_start: usize, token_end: usize, verbatim: bool }

fn syllable_spans(text: &str, prot: &[(usize, usize)]) -> Vec<Span> {
    let mut out = Vec::new();
    let mut k = 0;
    for m in TOKEN.find_iter(text) {
        let i = m.end() - m.as_str().trim_start_matches(|c| LEAD.contains(c)).len();
        let mut b = m.end();
        while k < prot.len() && prot[k].1 <= i { k += 1; }
        if k < prot.len() {
            if prot[k].0 <= i { continue; }
            b = b.min(prot[k].0);
        }
        let core = text[i..b].trim_end_matches(|c| TRAIL.contains(c));
        if !ALNUM.is_match(core) { continue; }
        out.push(Span { core: core.to_string(), core_start: i, core_end: i + core.len(), token_start: m.start(), token_end: b,
                        verbatim: NUMBERISH.is_match(core) || PATH.is_match(core) });
    }
    out
}

/// Lục bát (6/8), or lines that all have the same 4 to 8 syllables.
fn is_verse(lines: &[&str]) -> bool {
    let n: Vec<usize> = lines.iter().map(|l| TOKEN.find_iter(l).count()).collect();
    n.len() >= 4 && (n.iter().all(|x| *x == n[0]) && (4..=8).contains(&n[0])
        || n[0] + n[1] == 14 && (n[0] == 6 || n[0] == 8) && n.iter().enumerate().all(|(k, x)| *x == n[k % 2]))
}

pub fn argmax(row: &[f32]) -> usize { row.iter().enumerate().fold(0, |b, (i, v)| if *v > row[b] { i } else { b }) }

pub fn oov_id(lower: &str, n_vocab: u64, buckets: u64) -> i64 {
    let mut h = Blake2bVar::new(8).unwrap();
    h.update(lower.as_bytes());
    let mut d = [0u8; 8];
    h.finalize_variable(&mut d).unwrap();
    (1 + n_vocab + u64::from_le_bytes(d) % buckets) as i64
}

pub type Res<T> = Result<T, Box<dyn std::error::Error>>;

/// None = the default of the mode, or automatic for join_lines.
#[derive(Default)]
pub struct Options { pub mode: Mode, pub capitalize_first: Option<bool>, pub ensure_final_period: bool, pub join_lines: Option<bool> }
#[derive(Default, Clone, Copy, PartialEq)]
pub enum Mode { #[default] Restore, Preserve, Stream }

pub struct CunCapu { session: Session, syll: HashMap<String, i64>, chars: HashMap<String, i64>, buckets: u64 }

impl CunCapu {
    pub fn new(session: Session, vocab: &Value) -> Self {
        let map = |key: &str| vocab[key].as_object().unwrap().iter().map(|(k, v)| (k.clone(), v.as_i64().unwrap())).collect();
        CunCapu { session, syll: map("syll"), chars: map("chars"), buckets: vocab["hash_buckets"].as_u64().unwrap() }
    }

    /// One window of syllables: punct logits [T*6] and case logits [T*5].
    fn run(&mut self, sylls: &[&str]) -> Res<(Vec<f32>, Vec<f32>)> {
        let t = sylls.len();
        let (mut ids, mut chr) = (vec![0i64; t], vec![0i64; t * MAX_CHARS]);
        let (mut cmask, mut feats) = (vec![0f32; t * MAX_CHARS], Vec::with_capacity(t * 4));
        for (k, s) in sylls.iter().enumerate() {
            let low = s.to_lowercase();
            ids[k] = self.syll.get(&low).copied().unwrap_or_else(|| oov_id(&low, self.syll.len() as u64, self.buckets));
            for (j, c) in low.chars().take(MAX_CHARS).enumerate() {
                chr[k * MAX_CHARS + j] = self.chars.get(c.encode_utf8(&mut [0; 4]) as &str).copied().unwrap_or(0);
                cmask[k * MAX_CHARS + j] = 1.0;
            }
            let title = UPPER.is_match(first(s)) && s[first(s).len()..] == low[first(&low).len()..];
            feats.extend([DIGIT.is_match(s), NON_ALNUM.is_match(&low), title, longer(s) && is_upper(s)].map(|x| x as u8 as f32));
        }
        let out = self.session.run(ort::inputs![
            "syll_ids"  => Tensor::from_array(([1, t], ids))?,
            "char_ids"  => Tensor::from_array(([1, t, MAX_CHARS], chr))?,
            "char_mask" => Tensor::from_array(([1, t, MAX_CHARS], cmask))?,
            "feats"     => Tensor::from_array(([1, t, 4], feats))?,
            "mask"      => Tensor::from_array(([1, t, 1], vec![1f32; t]))?,
        ])?;
        Ok((out["punct_logits"].try_extract_tensor::<f32>()?.1.to_vec(), out["case_logits"].try_extract_tensor::<f32>()?.1.to_vec()))
    }

    fn predict_windows(&mut self, sylls: &[&str], min_margin: f32, case_now: Option<&[Option<usize>]>, end_bias: f32) -> Res<(Vec<usize>, Vec<usize>)> {
        let (n, mut p_ids, mut c_ids, mut s) = (sylls.len(), Vec::new(), Vec::new(), 0);
        while n > 0 {
            let e = (s + WINDOW).min(n);
            let (lo, hi) = (if s == 0 { 0 } else { CONTEXT }, if e == n { e - s } else { WINDOW - CONTEXT });
            let (mut p, c) = self.run(&sylls[s..e])?;
            if e == n { p[(e - s - 1) * 6] += end_bias; }
            for t in lo..hi {
                let (pr, cr) = (&p[t * 6..t * 6 + 6], &c[t * 5..t * 5 + 5]);
                let (pb, cb) = (argmax(pr), argmax(cr));
                p_ids.push(if min_margin > 0.0 && pr[pb] - pr[0] < min_margin { 0 } else { pb });
                c_ids.push(case_now.and_then(|x| x[s + t]).filter(|now| cr[cb] - cr[*now] < CASED_MIN_MARGIN).unwrap_or(cb));
            }
            if e == n { break; }
            s += WINDOW - 2 * CONTEXT;
        }
        Ok((p_ids, c_ids))
    }

    /// With 3 or more hesitation sounds the model reads the line without them.
    fn predict_labels(&mut self, sylls: &[&str], min_margin: f32, case_now: Option<&[Option<usize>]>, end_bias: f32) -> Res<(Vec<usize>, Vec<usize>)> {
        let n = sylls.len();
        let low: Vec<String> = sylls.iter().map(|s| s.to_lowercase()).collect();
        let kept: Vec<bool> = (0..n).map(|k| !(k > 0 && FILLERS.contains(&low[k].as_str()) && !NOT_FILLER_AFTER.contains(&low[k - 1].as_str()))).collect();
        let keep: Vec<usize> = (0..n).filter(|k| kept[*k]).collect();
        if n - keep.len() < MIN_FILLERS { return self.predict_windows(sylls, min_margin, case_now, end_bias); }
        let read: Vec<&str> = keep.iter().map(|k| sylls[*k]).collect();
        let now: Option<Vec<Option<usize>>> = case_now.map(|x| keep.iter().map(|k| x[*k]).collect());
        let (p, c) = self.predict_windows(&read, min_margin, now.as_deref(), end_bias)?;
        let (mut p_ids, mut c_ids, last) = (vec![0; n], vec![0; n], keep[keep.len() - 1]);
        for (a, k) in keep.iter().enumerate() { (p_ids[*k], c_ids[*k]) = (p[a], c[a]); }
        for k in 1..last {
            if !kept[k] && matches!(p_ids[k - 1], 2 | 4 | 5) && kept[k - 1] && kept[k + 1] { p_ids[k] = 1; }
        }
        if last < n - 1 && p_ids[last] != 0 { (p_ids[n - 1], p_ids[last]) = (p_ids[last], 1); }
        Ok((p_ids, c_ids))
    }

    /// Are these lines one paragraph with soft line breaks? Cheap rules first, then the model at the line ends.
    fn soft_wrapped(&mut self, lines: &[&str]) -> Res<bool> {
        if lines.len() < 2 || is_verse(lines) || lines[1..].iter().filter(|l| LIST.is_match(l)).count() * 10 >= lines.len() { return Ok(false); }
        let open: Vec<&str> = lines.windows(2).filter(|w| !ends_with(w[0], LINE_DONE)).map(|w| first(w[1].trim_start_matches(is_space))).collect();
        if open.is_empty() { return Ok(false); }
        let cased = lines.iter().any(|l| UPPER.is_match(l)) && lines.iter().any(|l| l.to_uppercase() != **l);
        if cased && open.iter().filter(|ch| LOWER.is_match(ch) || DIGIT.is_match(ch)).count() * 2 < open.len() { return Ok(false); }
        let (mut cores, mut ends): (Vec<String>, Vec<usize>) = (Vec::new(), Vec::new());
        for line in lines {
            let add = syllable_spans(line, &protected_spans(line));
            if !add.is_empty() && !cores.is_empty() { ends.push(cores.len() - 1); }
            cores.extend(add.into_iter().map(|sp| sp.core));
            if cores.len() > WRAP_SYLLABLES { break; }
        }
        cores.truncate(WRAP_SYLLABLES);
        ends.retain(|k| k + 1 < cores.len());
        if ends.is_empty() { return Ok(false); }
        let (p, _) = self.run(&cores.iter().map(String::as_str).collect::<Vec<_>>())?;
        let (centre, minimum) = if cased { WRAP_CASED } else { WRAP_LOWER };
        let sum: f64 = ends.iter().map(|k| {
            let row = &p[k * 6..k * 6 + 6];
            let odds = |x: f32| ((x - row[argmax(row)]) as f64).exp();
            odds(row[0]) / row.iter().map(|x| odds(*x)).sum::<f64>() - centre
        }).sum();
        Ok(sum >= minimum)
    }

    pub fn restore(&mut self, text: &str, opt: &Options) -> Res<String> {
        let join_lines = if opt.mode == Mode::Stream { opt.join_lines.or(Some(false)) } else { opt.join_lines };
        let text: String = text.nfc().collect();
        let mut blocks = Vec::new(); // prose at even places, text to copy at odd places
        let mut pos = 0;
        for m in BREAK.find_iter(&text) {
            blocks.extend([&text[pos..m.start()], m.as_str()]);
            pos = m.end();
        }
        blocks.push(&text[pos..]);
        let several = blocks.iter().step_by(2).filter(|b| !blank(b)).count() > 1;
        let marked = blocks.iter().step_by(2).any(|b| HAS_MARK.is_match(b));
        let mut out = String::new();
        for (i, block) in blocks.iter().enumerate() {
            if i % 2 == 1 || blank(block) { out += block; continue; }
            let joined = match join_lines {
                Some(x) => x,
                None => self.soft_wrapped(&block.trim_matches('\n').split('\n').collect::<Vec<_>>())?,
            };
            let parts: Vec<&str> = if joined { vec![block] } else { block.split('\n').collect() };
            let many = several || parts.iter().filter(|p| !blank(p)).count() > 1;
            for (k, p) in parts.iter().enumerate() {
                if k > 0 { out.push('\n'); }
                let mut bias = if many { LINE_END_NONE_BIAS } else { 0.0 };
                if many && marked && is_upper(first(p.trim_start_matches(is_space))) { bias += PUNCTUATED_MIN_MARGIN; }
                if blank(p) { out += p } else { out += &self.restore_line(p, opt, bias)? }
            }
        }
        Ok(out)
    }

    fn restore_line(&mut self, line: &str, opt: &Options, end_bias: f32) -> Res<String> {
        let prot = protected_spans(line);
        let spans = syllable_spans(line, &prot);
        if spans.is_empty() { return Ok(line.to_string()); }
        let capitalize_first = opt.capitalize_first.unwrap_or(opt.mode != Mode::Stream);
        let trails: Vec<String> = spans.iter().map(|sp| line[sp.core_end..sp.token_end].to_string() + detached(&line[sp.token_end..])).collect();
        let cores: Vec<&str> = spans.iter().map(|sp| sp.core.as_str()).collect();
        let low: Vec<String> = cores.iter().map(|c| c.to_lowercase()).collect();
        let punctuated = trails.iter().any(|t| t.contains(MARKS));
        let letters: Vec<usize> = (0..cores.len()).filter(|i| ALPHA.is_match(cores[*i])).collect();
        let capped = letters.iter().filter(|i| cores[**i] != low[**i]).count();
        let case_now: Option<Vec<Option<usize>>> = (punctuated && capped > 0 && capped * 2 <= letters.len())
            .then(|| (0..cores.len()).map(|i| (0..5).find(|lab| apply_case(&low[i], *lab) == cores[i])).collect());
        let (p_ids, c_ids) = self.predict_labels(&cores, if punctuated { PUNCTUATED_MIN_MARGIN } else { 0.0 }, case_now.as_deref(), end_bias)?;
        let is_caps: Vec<bool> = cores.iter().map(|c| longer(c) && is_upper(c)).collect();
        let caps = is_caps.iter().filter(|x| **x).count();
        let keep_caps = caps > 0 && caps * 2 <= letters.len();
        let mut inner: Vec<bool> = cores.iter().map(|c| has_inner_capital(c)).collect();
        let inner_count = inner.iter().filter(|x| **x).count();
        if inner_count > 1 && inner_count * 2 > letters.iter().filter(|i| longer(cores[**i])).count() { inner.fill(false); }
        let quotes: Vec<(usize, usize)> = QUOTES.find_iter(line).map(|m| (m.start(), m.end())).collect();
        let protected_starts: HashSet<usize> = prot.iter().map(|p| p.0).collect();

        let (mut out, mut deferred, mut prev_terminal, mut intact) = (String::new(), "", false, true);
        let (mut pos, mut q, mut k) = (0, 0, 0);
        for (i, sp) in spans.iter().enumerate() {
            let last = i == spans.len() - 1;
            let keep = sp.verbatim || inner[i] || opt.mode != Mode::Restore && sp.core != low[i] || keep_caps && is_caps[i];
            let mut core = if keep { sp.core.clone() } else { apply_case(&low[i], c_ids[i]) };
            if !(sp.verbatim || inner[i] || DIGIT_UNIT.is_match(&sp.core)) && (prev_terminal || i == 0 && capitalize_first) { core = upper_first_alpha(&core); }
            let mut mark = if trails[i].contains(MARKS) { "" } else { PUNCT[p_ids[i]] };
            while q < quotes.len() && quotes[q].1 < sp.token_end { q += 1; }
            if no_mark_before(&line[sp.token_end..]) || q < quotes.len() && quotes[q].0 < sp.token_end { mark = ""; }
            while k < prot.len() && prot[k].0 < sp.core_end { k += 1; }
            if mark.contains(TERMINAL) && k < prot.len() && prot[k].0 < spans.get(i + 1).map_or(line.len(), |s| s.token_start) {
                (deferred, mark) = (mark, "");
            }
            if protected_starts.contains(&sp.token_end) || opt.mode == Mode::Stream && last { mark = ""; }
            prev_terminal = mark.contains(TERMINAL) || trails[i].contains(TERMINAL);
            intact &= core.to_lowercase() == low[i];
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
        if !deferred.is_empty() && opt.mode == Mode::Restore && !ends_with(&out, MARKS) { out = append_mark(&out, deferred); }
        if opt.ensure_final_period && opt.mode != Mode::Stream && !ends_with(&out, TERMINAL) { out = append_mark(&out, "."); }
        let mut from = 0;
        for (a, b) in &prot {
            match out[from..].find(&line[*a..*b]) {
                Some(at) => from += at + b - a,
                None => { intact = false; break; }
            }
        }
        if intact { return Ok(out); }
        let sp = &spans[0]; // never return changed content: only the first letter
        if !capitalize_first || sp.verbatim || inner[0] || DIGIT_UNIT.is_match(&sp.core) { return Ok(line.to_string()); }
        Ok(format!("{}{}{}", &line[..sp.core_start], upper_first_alpha(&sp.core), &line[sp.core_end..]))
    }
}
