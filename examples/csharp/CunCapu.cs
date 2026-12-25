// CunCAPU in C#: the same output as Restorer.restore() of src/cuncapu (docs/ONNX_CONTRACT.md).
using System.Buffers.Binary;
using System.Globalization;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Blake2Fast;
using Microsoft.ML.OnnxRuntime;
using Microsoft.ML.OnnxRuntime.Tensors;

public sealed class CunCapu {
    // Constants of this model version; they are fitted together with the weights.
    const float PunctuatedMinMargin = 2.5f, CasedMinMargin = 3.0f, LineEndNoneBias = 1.75f;
    static readonly (double Centre, double Minimum) WrapLower = (0.70, 0.27), WrapCased = (0.50, -0.20);
    const int WrapSyllables = 200, MinFillers = 3;

    const int Window = 512, Context = 128, MaxChars = 16;
    static readonly string[] Punct = { "", ",", ".", ":", "?", "!" };
    const string Lead = "([{\u201c\u2018\u201e\u201a\u2039\u300c\u300e\u300a\u3010\u301d\"'`\u00ab";
    const string Trail = ".,;:?!)]}%\u201d\u2019\u203a\u300d\u300f\u300b\u3011\u301e\"\u00bb";
    static readonly HashSet<string> Fillers = new() { "ờ", "ờm", "ừm", "uhm", "uhmm", "ừmm", "ờờ" };
    static readonly HashSet<string> NotFillerAfter = new() { "ậm", "ỡm", "ầm", "ù", "à" };

    // Character classes of Python's re and str; .NET's own \s and \w differ.
    // shortcut: .NET patterns see UTF-16 units, so letters above U+FFFF inside an e-mail or path are not matched.
    const string Blank = @"\t\x0b-\r\x1c-\x20\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000", S = @"\n" + Blank, W = @"\p{L}\p{N}_";
    static Regex Re(string p, RegexOptions o = RegexOptions.None) => new(p, o | RegexOptions.CultureInvariant | RegexOptions.Compiled);
    static readonly Regex Token = Re($"[^{S}]+");
    static readonly Regex[] Protected = { Re("```.*?```", RegexOptions.Singleline), Re(@"`[^`\n]+`"),
        Re($@"https?://[^{S}<>""']+|www\.[^{S}<>""']+"), Re($@"(?<![{W}.+-])[{W}.+-]+@[{W}-]+(?:\.[{W}-]+)+"), Re(@"""[^""\n]+""") };
    static readonly Regex Numberish = Re(@"\A(?:\p{Nd}{1,2}[/-]\p{Nd}{1,2}(?:[/-]\p{Nd}{2,4})?|\p{Nd}{1,2}:\p{Nd}{2}(?::\p{Nd}{2})?"
        + $@"|v?\p{{Nd}}+\.\p{{Nd}}+\.\p{{Nd}}+(?:[-+][{W}.-]+)?"
        + @"|[+-]?(?:\p{Nd}{1,3}(?:[.,]\p{Nd}{3})+(?:[.,]\p{Nd}+)?|\p{Nd}+(?:[.,]\p{Nd}+)?)(?:%|đ|₫)?)\z", RegexOptions.IgnoreCase);
    static readonly Regex PathToken = Re($@"\A(?:(?:~/|/|\./|\.\./)?(?:[{W}.-]+/)+[{W}.-]+\.[{W}]{{1,6}}|(?:~/|/)(?:[{W}.-]+/)*[{W}.-]+)\z");
    static readonly Regex Detached = Re($@"\G[{Blank}]+([.,;:?!]+)(?![^{S}])");
    static readonly Regex NoMarkBefore = Re($@"\G[{Blank}]+(?:\(|[–—-](?![^{S}]))");
    static readonly Regex HasMark = Re($@"[{W}][.,;:?!](?![^{S}])");
    static readonly Regex DigitUnit = Re(@"\A[^\p{L}\p{Nl}\p{No}]*\p{Nd}[\p{L}\p{Nl}\p{No}]");
    static readonly Regex Quotes = Re(@"“[^”\n]+”|‘[^’\n]+’|""[^""\n]+""");
    static readonly Regex Break = Re(@"(?<![^\n])[ \t]*```[^`\n]*\n(?:(?s:.*?)\n)?[ \t]*```[^\n]*"
        + @"|(?<![^\n])(?:[0-9]+[ \t\r]*\n)?[ \t]*[0-9:.,]+ --> [^\n]*|\n[ \t\r]*\n");
    static readonly Regex ListItem = Re($@"\A[{S}]*(?:[-–—•*+·▪►✓>|#]|\(?(?:\p{{Nd}}{{1,3}}|[a-zđ]|[ivx]{{1,4}})[.)/][{S}]"
        + $@"|(?:bước|bài|chương|điều|phần|câu)[{S}]+\p{{Nd}}+(?![{W}]))", RegexOptions.IgnoreCase);

    static UnicodeCategory Cat(Rune r) => Rune.GetUnicodeCategory(r);
    static bool Alpha(Rune r) => Rune.IsLetter(r);
    static bool Alnum(Rune r) => Rune.IsLetter(r) || Rune.IsNumber(r);
    static bool Upper(Rune r) => Cat(r) == UnicodeCategory.UppercaseLetter || r.Value is >= 0x2160 and <= 0x216f or >= 0x24b6 and <= 0x24cf;
    static bool Lower(Rune r) => Cat(r) == UnicodeCategory.LowercaseLetter || r.Value is 0xaa or 0xba or >= 0x2b0 and <= 0x2b8 or 0x2c0 or 0x2c1
        or >= 0x2e0 and <= 0x2e4 or >= 0x1d2c and <= 0x1d6a or 0x1d78 or >= 0x1d9b and <= 0x1dbf or 0x2071 or 0x207f
        or >= 0x2090 and <= 0x209c or >= 0x2170 and <= 0x217f or >= 0x24d0 and <= 0x24e9;
    static bool Digit(Rune r) => Rune.IsDigit(r) || r.IsBmp && "²³¹⁰⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⓪⓿".Contains((char)r.Value) || r.Value is >= 0x2460 and <= 0x2468
        or >= 0x2474 and <= 0x247c or >= 0x2488 and <= 0x2490 or >= 0x24f5 and <= 0x24fd or >= 0x2776 and <= 0x277e or >= 0x2780 and <= 0x2788 or >= 0x278a and <= 0x2792;
    static bool Any(string s, Func<Rune, bool> test) { foreach (var r in s.EnumerateRunes()) if (test(r)) return true; return false; }
    static int Len(string s) { int n = 0; foreach (var _ in s.EnumerateRunes()) n++; return n; }
    static string First(string s) => s.Length > 1 && char.IsSurrogatePair(s, 0) ? s[..2] : s.Length > 0 ? s[..1] : "";
    static bool IsUpper(string s) => Any(s, Upper) && !Any(s, r => Lower(r) || Cat(r) == UnicodeCategory.TitlecaseLetter);  // str.isupper()

    // shortcut: .NET maps one letter to one letter; of the longer mappings only "ß" and "İ" are here.
    static string ToLower(string s) => s.Replace("İ", "i\u0307").ToLowerInvariant();
    static string ToUpper(string s) => s.ToUpperInvariant().Replace("ß", "SS").Replace('ı', 'I');

    static bool IsSpace(char c) => c <= ' ' ? c is >= '\t' and <= '\r' or >= '\x1c' : c is '\x85' or '\xa0' or '\u1680' or >= '\u2000' and <= '\u200a'
        or '\u2028' or '\u2029' or '\u202f' or '\u205f' or '\u3000';
    static string RStrip(string s) { int e = s.Length; while (e > 0 && IsSpace(s[e - 1])) e--; return s[..e]; }
    static string LStrip(string s) { int b = 0; while (b < s.Length && IsSpace(s[b])) b++; return s[b..]; }
    static bool IsBlank(string s) => RStrip(s).Length == 0;
    static bool EndsWith(string s, string any) => s.Length > 0 && any.Contains(s[^1]);
    static bool HasAny(string s, string any) => s.IndexOfAny(any.ToCharArray()) >= 0;
    static string AppendMark(string line, string mark) { var t = RStrip(line); return t + mark + line[t.Length..]; }
    static string Capital(string s) { var f = First(s); return ToUpper(f) + ToLower(s[f.Length..]); }

    static string ApplyCase(string low, int label) {
        var f = First(low);
        int last = low.Length - (low.Length > 1 && char.IsLowSurrogate(low[^1]) ? 2 : 1);
        return label switch {
            1 => Capital(low), 2 => ToUpper(low), 3 => f + Capital(low[f.Length..]), 4 => ToUpper(low[..last]) + low[last..], _ => low };
    }

    static string UpperFirstAlpha(string text) {
        int i = 0;
        foreach (var r in text.EnumerateRunes()) {
            if (Alpha(r)) {
                string ch = r.ToString(), up = ToUpper(ch);
                return ToLower(up) == ToLower(ch) ? text[..i] + up + text[(i + ch.Length)..] : text;
            }
            i += r.Utf16SequenceLength;
        }
        return text;
    }

    static bool HasInnerCapital(string core) => Any(core[First(core).Length..], Upper) && Any(core, Lower);

    /// <summary>"..." is a literal (JSON, code, a command) when it is ASCII or touches { } [ ] = or '":'.</summary>
    static bool IsLiteralQuote(string text, int a, int b) {
        if (Ascii.IsValid(text.AsSpan(a, b - a))) return true;
        while (a > 0 && IsSpace(text[a - 1])) a--;
        while (b < text.Length && IsSpace(text[b])) b++;
        return a > 0 && "{}[]=".Contains(text[a - 1]) || a > 1 && text[a - 2] == '"' && text[a - 1] == ':' || b < text.Length && "{}[]=:".Contains(text[b]);
    }

    static List<(int A, int B)> ProtectedSpans(string text) {
        var found = new List<(int A, int B, int Prio)>();
        for (int p = 0; p < Protected.Length; p++)
            foreach (Match m in Protected[p].Matches(text))
                if (p != 4 || IsLiteralQuote(text, m.Index, m.Index + m.Length)) found.Add((m.Index, m.Index + m.Length, p));
        var kept = new List<(int A, int B)>();
        foreach (var (a, b, _) in found.OrderBy(f => (f.A, f.Prio))) if (kept.Count == 0 || a >= kept[^1].B) kept.Add((a, b));
        return kept;
    }

    record Span(string Core, int CoreStart, int CoreEnd, int TokenStart, int TokenEnd, bool Verbatim);

    static List<Span> SyllableSpans(string text, List<(int A, int B)> prot) {
        var spans = new List<Span>();
        int k = 0;
        foreach (Match m in Token.Matches(text)) {
            int i = m.Index, b = m.Index + m.Length;
            while (i < b && Lead.Contains(text[i])) i++;
            while (k < prot.Count && prot[k].B <= i) k++;
            if (k < prot.Count) {
                if (prot[k].A <= i) continue;
                b = Math.Min(b, prot[k].A);
            }
            int j = b;
            while (j > i && Trail.Contains(text[j - 1])) j--;
            if (j <= i) continue;
            var core = text[i..j];
            if (Any(core, Alnum)) spans.Add(new(core, i, j, m.Index, b, Numberish.IsMatch(core) || PathToken.IsMatch(core)));
        }
        return spans;
    }

    /// <summary>Lục bát (6/8), or lines that all have the same 4 to 8 syllables.</summary>
    static bool IsVerse(string[] lines) {
        var n = lines.Select(l => Token.Matches(l).Count).ToArray();
        return n.Length >= 4 && (n.All(x => x == n[0]) && n[0] is >= 4 and <= 8
            || n[0] + n[1] == 14 && n[0] is 6 or 8 && n.Select((x, k) => x == n[k % 2]).All(x => x));
    }

    static int ArgMax(float[] a, int from, int n) { int b = 0; for (int k = 1; k < n; k++) if (a[from + k] > a[from + b]) b = k; return b; }

    readonly InferenceSession session;
    readonly Dictionary<string, long> syll, chars;
    readonly ulong buckets;

    public CunCapu(InferenceSession session, JsonElement vocab) {
        this.session = session;
        syll = vocab.GetProperty("syll").EnumerateObject().ToDictionary(p => p.Name, p => p.Value.GetInt64());
        chars = vocab.GetProperty("chars").EnumerateObject().ToDictionary(p => p.Name, p => p.Value.GetInt64());
        buckets = vocab.GetProperty("hash_buckets").GetUInt64();
    }

    public static long OovId(string lower, ulong nVocab, ulong buckets) =>
        (long)(1 + nVocab + BinaryPrimitives.ReadUInt64LittleEndian(Blake2b.ComputeHash(8, Encoding.UTF8.GetBytes(lower))) % buckets);

    /// <summary>One window of syllables: punct logits [T*6] and case logits [T*5].</summary>
    (float[] P, float[] C) Run(List<string> sylls) {
        int T = sylls.Count;
        long[] ids = new long[T], chr = new long[T * MaxChars];
        float[] cmask = new float[T * MaxChars], feats = new float[T * 4], mask = new float[T];
        Array.Fill(mask, 1f);
        for (int t = 0; t < T; t++) {
            string s = sylls[t], low = ToLower(s), f = First(s);
            ids[t] = syll.TryGetValue(low, out var id) ? id : OovId(low, (ulong)syll.Count, buckets);
            feats[t * 4] = Any(s, Digit) ? 1 : 0;
            feats[t * 4 + 1] = Any(low, r => !Alnum(r)) ? 1 : 0;
            feats[t * 4 + 2] = Any(f, Upper) && s[f.Length..] == low[First(low).Length..] ? 1 : 0;
            feats[t * 4 + 3] = Len(s) > 1 && IsUpper(s) ? 1 : 0;
            int j = t * MaxChars;
            foreach (var r in low.EnumerateRunes()) {
                if (j == (t + 1) * MaxChars) break;
                chr[j] = chars.GetValueOrDefault(r.ToString());
                cmask[j++] = 1f;
            }
        }
        using var res = session.Run(new[] {
            NamedOnnxValue.CreateFromTensor("syll_ids", new DenseTensor<long>(ids, new[] { 1, T })),
            NamedOnnxValue.CreateFromTensor("char_ids", new DenseTensor<long>(chr, new[] { 1, T, MaxChars })),
            NamedOnnxValue.CreateFromTensor("char_mask", new DenseTensor<float>(cmask, new[] { 1, T, MaxChars })),
            NamedOnnxValue.CreateFromTensor("feats", new DenseTensor<float>(feats, new[] { 1, T, 4 })),
            NamedOnnxValue.CreateFromTensor("mask", new DenseTensor<float>(mask, new[] { 1, T, 1 })) });
        float[] Get(string name) => res.First(r => r.Name == name).AsTensor<float>().ToArray();
        return (Get("punct_logits"), Get("case_logits"));
    }

    (int[] P, int[] C) PredictWindows(List<string> sylls, float minMargin, int[]? caseNow, float endBias) {
        int n = sylls.Count;
        int[] pIds = new int[n], cIds = new int[n];
        for (int s = 0; n > 0; s += Window - 2 * Context) {
            int e = Math.Min(s + Window, n), lo = s == 0 ? 0 : Context, hi = e == n ? e - s : Window - Context;
            var (P, C) = Run(sylls.GetRange(s, e - s));
            if (e == n) P[(e - s - 1) * 6] += endBias;
            for (int t = lo; t < hi; t++) {
                int p = ArgMax(P, t * 6, 6), c = ArgMax(C, t * 5, 5), now = caseNow?[s + t] ?? -1;
                pIds[s + t] = minMargin > 0 && P[t * 6 + p] - P[t * 6] < minMargin ? 0 : p;
                cIds[s + t] = now >= 0 && C[t * 5 + c] - C[t * 5 + now] < CasedMinMargin ? now : c;
            }
            if (e == n) break;
        }
        return (pIds, cIds);
    }

    /// <summary>With 3 or more hesitation sounds the model reads the line without them.</summary>
    (int[] P, int[] C) PredictLabels(List<string> sylls, float minMargin, int[]? caseNow, float endBias) {
        int n = sylls.Count;
        var kept = sylls.Select((s, k) => !(k > 0 && Fillers.Contains(ToLower(s)) && !NotFillerAfter.Contains(ToLower(sylls[k - 1])))).ToArray();
        var keep = Enumerable.Range(0, n).Where(k => kept[k]).ToArray();
        if (n - keep.Length < MinFillers) return PredictWindows(sylls, minMargin, caseNow, endBias);
        var (p, c) = PredictWindows(keep.Select(k => sylls[k]).ToList(), minMargin, caseNow == null ? null : keep.Select(k => caseNow[k]).ToArray(), endBias);
        int[] pIds = new int[n], cIds = new int[n];
        for (int a = 0; a < keep.Length; a++) { pIds[keep[a]] = p[a]; cIds[keep[a]] = c[a]; }
        int last = keep[^1];
        for (int k = 1; k < last; k++)
            if (!kept[k] && pIds[k - 1] is 2 or 4 or 5 && kept[k - 1] && kept[k + 1]) pIds[k] = 1;
        if (last < n - 1 && pIds[last] != 0) { pIds[n - 1] = pIds[last]; pIds[last] = 1; }
        return (pIds, cIds);
    }

    /// <summary>Are these lines one paragraph with soft line breaks? Cheap rules first, then the model at the line ends.</summary>
    bool SoftWrapped(string[] lines) {
        if (lines.Length < 2 || IsVerse(lines) || lines.Skip(1).Count(l => ListItem.IsMatch(l)) * 10 >= lines.Length) return false;
        var open = lines.Skip(1).Where((_, i) => !EndsWith(RStrip(lines[i]), ".?!:;…”\"")).Select(l => First(LStrip(l))).ToList();
        if (open.Count == 0) return false;
        bool cased = lines.Any(l => Any(l, Upper)) && lines.Any(l => ToUpper(l) != l);
        if (cased && open.Count(ch => Any(ch, Lower) || Any(ch, Digit)) * 2 < open.Count) return false;
        var cores = new List<string>();
        var ends = new List<int>();
        foreach (var line in lines) {
            var add = SyllableSpans(line, ProtectedSpans(line));
            if (add.Count > 0 && cores.Count > 0) ends.Add(cores.Count - 1);
            cores.AddRange(add.Select(sp => sp.Core));
            if (cores.Count > WrapSyllables) break;
        }
        int size = Math.Min(cores.Count, WrapSyllables);
        ends.RemoveAll(k => k >= size - 1);
        if (ends.Count == 0) return false;
        var P = Run(cores.GetRange(0, size)).P;
        var (centre, minimum) = cased ? WrapCased : WrapLower;
        double sum = 0;
        foreach (int k in ends) {
            double max = P[k * 6 + ArgMax(P, k * 6, 6)], total = 0;
            for (int j = 0; j < 6; j++) total += Math.Exp(P[k * 6 + j] - max);
            sum += Math.Exp(P[k * 6] - max) / total - centre;
        }
        return sum >= minimum;
    }

    /// <summary>mode: restore, preserve or stream; capitalizeFirst null = not in stream mode; joinLines null = automatic.</summary>
    public string Restore(string text, string mode = "restore", bool? capitalizeFirst = null, bool ensureFinalPeriod = false, bool? joinLines = null) {
        if (mode is not ("restore" or "preserve" or "stream")) throw new ArgumentException($"unknown mode: {mode}");
        bool capital = capitalizeFirst ?? mode != "stream";
        if (mode == "stream") { ensureFinalPeriod = false; joinLines ??= false; }
        text = text.Normalize(NormalizationForm.FormC);
        var blocks = new List<string>();  // prose at even places, text to copy at odd places
        int pos = 0;
        foreach (Match m in Break.Matches(text)) { blocks.Add(text[pos..m.Index]); blocks.Add(m.Value); pos = m.Index + m.Length; }
        blocks.Add(text[pos..]);
        var prose = blocks.Where((_, i) => i % 2 == 0).ToList();
        bool several = prose.Count(b => !IsBlank(b)) > 1, marked = prose.Any(b => HasMark.IsMatch(b));
        var sb = new StringBuilder();
        for (int i = 0; i < blocks.Count; i++) {
            var block = blocks[i];
            if (i % 2 == 1 || IsBlank(block)) { sb.Append(block); continue; }
            var parts = joinLines ?? SoftWrapped(block.Trim('\n').Split('\n')) ? new[] { block } : block.Split('\n');
            bool many = several || parts.Count(p => !IsBlank(p)) > 1;
            sb.AppendJoin('\n', parts.Select(p => IsBlank(p) ? p : RestoreLine(p, mode, capital, ensureFinalPeriod,
                !many ? 0 : LineEndNoneBias + (marked && IsUpper(First(LStrip(p))) ? PunctuatedMinMargin : 0))));
        }
        return sb.ToString();
    }

    string RestoreLine(string line, string mode, bool capitalizeFirst, bool ensureFinalPeriod, float endBias) {
        const string marks = ".,;:?!", terminal = ".?!";
        var prot = ProtectedSpans(line);
        var spans = SyllableSpans(line, prot);
        if (spans.Count == 0) return line;
        var trails = spans.Select(sp => line[sp.CoreEnd..sp.TokenEnd] + Detached.Match(line, sp.TokenEnd).Groups[1].Value).ToArray();
        var cores = spans.Select(sp => sp.Core).ToList();
        var low = cores.Select(ToLower).ToArray();
        bool punctuated = trails.Any(t => HasAny(t, marks));
        int alpha = cores.Count(c => Any(c, Alpha)), capped = cores.Where((c, i) => c != low[i] && Any(c, Alpha)).Count();
        var caseNow = punctuated && capped > 0 && capped * 2 <= alpha
            ? cores.Select((c, i) => Array.FindIndex(new[] { 0, 1, 2, 3, 4 }, lab => ApplyCase(low[i], lab) == c)).ToArray() : null;
        var (pIds, cIds) = PredictLabels(cores, punctuated ? PunctuatedMinMargin : 0, caseNow, endBias);
        var isCaps = cores.Select(c => Len(c) > 1 && IsUpper(c)).ToArray();
        int caps = isCaps.Count(x => x);
        bool keepCaps = caps > 0 && caps * 2 <= alpha;
        var inner = cores.Select(HasInnerCapital).ToArray();
        int innerCount = inner.Count(x => x);
        if (innerCount > 1 && innerCount * 2 > cores.Count(c => Len(c) > 1 && Any(c, Alpha))) Array.Clear(inner);
        var quotes = Quotes.Matches(line).Select(m => (A: m.Index, B: m.Index + m.Length)).ToList();
        var protectedStarts = prot.Select(p => p.A).ToHashSet();

        var sb = new StringBuilder();
        bool prevTerminal = false, intact = true;
        string deferred = "";
        int pos = 0, q = 0, k = 0;
        for (int i = 0; i < spans.Count; i++) {
            var sp = spans[i];
            bool last = i == spans.Count - 1;
            bool keep = sp.Verbatim || inner[i] || mode != "restore" && sp.Core != low[i] || keepCaps && isCaps[i];
            var core = keep ? sp.Core : ApplyCase(low[i], cIds[i]);
            if (!(sp.Verbatim || inner[i] || DigitUnit.IsMatch(sp.Core)) && (prevTerminal || i == 0 && capitalizeFirst)) core = UpperFirstAlpha(core);
            var mark = HasAny(trails[i], marks) ? "" : Punct[pIds[i]];
            while (q < quotes.Count && quotes[q].B < sp.TokenEnd) q++;
            if (NoMarkBefore.IsMatch(line, sp.TokenEnd) || q < quotes.Count && quotes[q].A < sp.TokenEnd) mark = "";
            while (k < prot.Count && prot[k].A < sp.CoreEnd) k++;
            if (HasAny(mark, terminal) && k < prot.Count && prot[k].A < (last ? line.Length : spans[i + 1].TokenStart)) {
                deferred = mark;
                mark = "";
            }
            if (protectedStarts.Contains(sp.TokenEnd) || mode == "stream" && last) mark = "";
            prevTerminal = HasAny(mark, terminal) || HasAny(trails[i], terminal);
            intact &= ToLower(core) == low[i];
            sb.Append(line, pos, sp.CoreStart - pos).Append(core);
            pos = sp.CoreEnd;
            if (mark != "") { sb.Append(line, pos, sp.TokenEnd - pos).Append(mark); pos = sp.TokenEnd; }
        }
        var text = sb.Append(line, pos, line.Length - pos).ToString();
        if (deferred != "" && mode == "restore" && !EndsWith(RStrip(text), marks)) text = AppendMark(text, deferred);
        if (ensureFinalPeriod && !EndsWith(RStrip(text), terminal)) text = AppendMark(text, ".");
        int from = 0;
        foreach (var (a, b) in prot) {
            int at = intact ? text.IndexOf(line[a..b], from, StringComparison.Ordinal) : -1;
            if (at < 0) { intact = false; break; }
            from = at + b - a;
        }
        if (intact) return text;
        var head = spans[0];  // never return changed content: only the first letter
        return capitalizeFirst && !(head.Verbatim || inner[0] || DigitUnit.IsMatch(head.Core))
            ? line[..head.CoreStart] + UpperFirstAlpha(head.Core) + line[head.CoreEnd..] : line;
    }
}
