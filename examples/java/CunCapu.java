// CunCAPU in Java: the same output as Restorer.restore() of src/cuncapu (docs/ONNX_CONTRACT.md).
import ai.onnxruntime.*;
import com.google.gson.*;
import org.bouncycastle.crypto.digests.Blake2bDigest;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;

public class CunCapu {
  // Constants of this model version; they are fitted together with the weights.
  static final float PUNCTUATED_MIN_MARGIN = 2.5f, CASED_MIN_MARGIN = 3.0f, LINE_END_NONE_BIAS = 1.75f;
  static final double[] WRAP_LOWER = {0.70, 0.27}, WRAP_CASED = {0.50, -0.20};
  static final int WRAP_SYLLABLES = 200, MIN_FILLERS = 3;

  static final int WINDOW = 512, CONTEXT = 128, MAX_CHARS = 16;
  static final String[] PUNCT = {"", ",", ".", ":", "?", "!"};
  static final String LEAD = "([{\u201c\u2018\u201e\u201a\u2039\u300c\u300e\u300a\u3010\u301d\"'`\u00ab";
  static final String TRAIL = ".,;:?!)]}%\u201d\u2019\u203a\u300d\u300f\u300b\u3011\u301e\"\u00bb";
  static final Set<String> FILLERS = Set.of("ờ", "ờm", "ừm", "uhm", "uhmm", "ừmm", "ờờ");
  static final Set<String> NOT_FILLER_AFTER = Set.of("ậm", "ỡm", "ầm", "ù", "à");

  // Character classes of Python's re and str (Java's own \s, \w and \d are ASCII only).
  static final String BLANK = "\\t\\x0b-\\r\\x1c-\\x20\\x85\\xa0\\x{1680}\\x{2000}-\\x{200a}\\x{2028}\\x{2029}\\x{202f}\\x{205f}\\x{3000}";
  static final String S = "\\n" + BLANK, W = "\\p{L}\\p{N}_";
  static final Pattern TOKEN = re("[^" + S + "]+"), ALNUM = re("[\\p{L}\\p{N}]"), ALPHA = re("\\p{L}"),
      NON_ALNUM = re("[^\\p{L}\\p{N}]"), NON_ASCII = re("[^\\x00-\\x7f]"), HAS_UPPER = re("\\p{IsUppercase}"), HAS_LOWER = re("\\p{IsLowercase}"),
      NOT_UPPER = re("[\\p{IsLowercase}\\p{Lt}]"), DIGIT = re("[\\p{Nd}²³¹⁰⁴-⁹₀-₉①-⑨⑴-⑼⒈-⒐⓪⓵-⓽⓿❶-❾➀-➈➊-➒]"),
      MARK = re("[.,;:?!]"), TERMINAL = re("[.?!]");
  static final Pattern[] PROTECTED = {re("(?s)```.*?```"), re("`[^`\\n]+`"),
      re("https?://[^" + S + "<>\"']+|www\\.[^" + S + "<>\"']+"),
      re("(?<![" + W + ".+-])[" + W + ".+-]+@[" + W + "-]+(?:\\.[" + W + "-]+)+"), re("\"[^\"\\n]+\"")};
  static final Pattern NUMBERISH = re("(?iu)\\p{Nd}{1,2}[/-]\\p{Nd}{1,2}(?:[/-]\\p{Nd}{2,4})?|\\p{Nd}{1,2}:\\p{Nd}{2}(?::\\p{Nd}{2})?"
      + "|v?\\p{Nd}+\\.\\p{Nd}+\\.\\p{Nd}+(?:[-+][" + W + ".-]+)?"
      + "|[+-]?(?:\\p{Nd}{1,3}(?:[.,]\\p{Nd}{3})+(?:[.,]\\p{Nd}+)?|\\p{Nd}+(?:[.,]\\p{Nd}+)?)(?:%|đ|₫)?");
  static final Pattern PATH = re("(?:~/|/|\\./|\\.\\./)?(?:[" + W + ".-]+/)+[" + W + ".-]+\\.[" + W + "]{1,6}"
      + "|(?:~/|/)(?:[" + W + ".-]+/)*[" + W + ".-]+");
  static final Pattern DETACHED = re("[" + BLANK + "]+([.,;:?!]+)(?![^" + S + "])");
  static final Pattern NO_MARK_BEFORE = re("[" + BLANK + "]+(?:\\(|[–—-](?![^" + S + "]))");
  static final Pattern HAS_MARK = re("[" + W + "][.,;:?!](?![^" + S + "])");
  static final Pattern DIGIT_UNIT = re("[^\\p{L}\\p{Nl}\\p{No}]*\\p{Nd}[\\p{L}\\p{Nl}\\p{No}]");
  static final Pattern QUOTES = re("“[^”\\n]+”|‘[^’\\n]+’|\"[^\"\\n]+\"");
  static final Pattern BREAK = re("(?<![^\\n])[ \\t]*```[^`\\n]*\\n(?:(?s:.*?)\\n)?[ \\t]*```[^\\n]*"
      + "|(?<![^\\n])(?:[0-9]+[ \\t\\r]*\\n)?[ \\t]*[0-9:.,]+ --> [^\\n]*|\\n[ \\t\\r]*\\n");
  static final Pattern LIST = re("(?iu)[" + S + "]*(?:[-–—•*+·▪►✓>|#]|\\(?(?:\\p{Nd}{1,3}|[a-zđ]|[ivx]{1,4})[.)/][" + S + "]"
      + "|(?:bước|bài|chương|điều|phần|câu)[" + S + "]+\\p{Nd}+(?![" + W + "]))");

  static Pattern re(String s) { return Pattern.compile(s); }
  static boolean has(Pattern p, String s) { return p.matcher(s).find(); }
  static String lower(String s) { return s.toLowerCase(Locale.ROOT); }
  static String upper(String s) { return s.toUpperCase(Locale.ROOT); }
  static int len(String s) { return s.codePointCount(0, s.length()); }
  static String first(String s) { return s.isEmpty() ? "" : s.substring(0, s.offsetByCodePoints(0, 1)); }
  static boolean isUpper(String s) { return has(HAS_UPPER, s) && !has(NOT_UPPER, s); }  // str.isupper()
  static boolean isSpace(char c) {
    return c <= ' ' ? c >= 9 && c <= 13 || c >= 0x1c : c == 0x85 || c == 0xa0 || c == 0x1680 || c >= 0x2000 && c <= 0x200a
        || c == 0x2028 || c == 0x2029 || c == 0x202f || c == 0x205f || c == 0x3000;
  }
  static String rstrip(String s) { int e = s.length(); while (e > 0 && isSpace(s.charAt(e - 1))) e--; return s.substring(0, e); }
  static String lstrip(String s) { int b = 0; while (b < s.length() && isSpace(s.charAt(b))) b++; return s.substring(b); }
  static boolean blank(String s) { return rstrip(s).isEmpty(); }
  static boolean endsWith(String s, String any) { return !s.isEmpty() && any.indexOf(s.charAt(s.length() - 1)) >= 0; }
  static int words(String s) { Matcher m = TOKEN.matcher(s); int n = 0; while (m.find()) n++; return n; }
  static boolean matchAt(Pattern p, String s, int at) {
    return p.matcher(s).region(at, s.length()).useTransparentBounds(true).useAnchoringBounds(false).lookingAt();
  }
  static String appendMark(String line, String mark) { String t = rstrip(line); return t + mark + line.substring(t.length()); }
  static String capital(String s) { String f = first(s); return upper(f) + lower(s.substring(f.length())); }

  static String applyCase(String low, int label) {
    String f = first(low);
    int last = low.length() - (low.length() > 1 && Character.isLowSurrogate(low.charAt(low.length() - 1)) ? 2 : 1);
    return switch (label) {
      case 1 -> capital(low);
      case 2 -> upper(low);
      case 3 -> f + capital(low.substring(f.length()));
      case 4 -> upper(low.substring(0, last)) + low.substring(last);
      default -> low;
    };
  }

  static String upperFirstAlpha(String text) {
    Matcher m = ALPHA.matcher(text);
    if (!m.find()) return text;
    String up = upper(m.group());
    return lower(up).equals(lower(m.group())) ? text.substring(0, m.start()) + up + text.substring(m.end()) : text;
  }

  static boolean hasInnerCapital(String core) { return has(HAS_UPPER, core.substring(first(core).length())) && has(HAS_LOWER, core); }

  /** "..." is a literal (JSON, code, a command) when it is ASCII or touches { } [ ] = or '":'. */
  static boolean isLiteralQuote(String text, int a, int b) {
    if (!has(NON_ASCII, text.substring(a, b))) return true;
    while (a > 0 && isSpace(text.charAt(a - 1))) a--;
    while (b < text.length() && isSpace(text.charAt(b))) b++;
    return a > 0 && "{}[]=".indexOf(text.charAt(a - 1)) >= 0 || text.startsWith("\":", a - 2)
        || b < text.length() && "{}[]=:".indexOf(text.charAt(b)) >= 0;
  }

  static List<int[]> protectedSpans(String text) {
    List<int[]> found = new ArrayList<>(), out = new ArrayList<>();
    for (int p = 0; p < PROTECTED.length; p++)
      for (Matcher m = PROTECTED[p].matcher(text); m.find();)
        if (p != 4 || isLiteralQuote(text, m.start(), m.end())) found.add(new int[]{m.start(), m.end(), p});
    found.sort((x, y) -> x[0] != y[0] ? x[0] - y[0] : x[2] - y[2]);
    for (int[] f : found) if (out.isEmpty() || f[0] >= out.get(out.size() - 1)[1]) out.add(f);
    return out;
  }

  record Span(String core, int coreStart, int coreEnd, int tokenStart, int tokenEnd, boolean verbatim) {}

  static List<Span> syllableSpans(String text, List<int[]> prot) {
    List<Span> out = new ArrayList<>();
    int k = 0;
    for (Matcher m = TOKEN.matcher(text); m.find();) {
      int i = m.start(), b = m.end();
      while (i < b && LEAD.indexOf(text.charAt(i)) >= 0) i++;
      while (k < prot.size() && prot.get(k)[1] <= i) k++;
      if (k < prot.size()) {
        if (prot.get(k)[0] <= i) continue;
        b = Math.min(b, prot.get(k)[0]);
      }
      int j = b;
      while (j > i && TRAIL.indexOf(text.charAt(j - 1)) >= 0) j--;
      if (j <= i) continue;
      String core = text.substring(i, j);
      if (has(ALNUM, core)) out.add(new Span(core, i, j, m.start(), b, NUMBERISH.matcher(core).matches() || PATH.matcher(core).matches()));
    }
    return out;
  }

  /** Lục bát (6/8), or lines that all have the same 4 to 8 syllables. */
  static boolean isVerse(String[] lines) {
    int[] n = Arrays.stream(lines).mapToInt(CunCapu::words).toArray();
    if (n.length < 4) return false;
    boolean same = n[0] >= 4 && n[0] <= 8, lucBat = n[0] + n[1] == 14 && (n[0] == 6 || n[0] == 8);
    for (int k = 0; k < n.length; k++) { same &= n[k] == n[0]; lucBat &= n[k] == n[k % 2]; }
    return same || lucBat;
  }

  static int argmax(float[] a, int from, int n) { int b = 0; for (int k = 1; k < n; k++) if (a[from + k] > a[from + b]) b = k; return b; }

  final OrtEnvironment env;
  final OrtSession session;
  final Map<String, Long> syll = new HashMap<>(), chars = new HashMap<>();
  final long buckets;

  public CunCapu(OrtEnvironment env, OrtSession session, JsonObject vocab) {
    this.env = env;
    this.session = session;
    vocab.getAsJsonObject("syll").entrySet().forEach(e -> syll.put(e.getKey(), e.getValue().getAsLong()));
    vocab.getAsJsonObject("chars").entrySet().forEach(e -> chars.put(e.getKey(), e.getValue().getAsLong()));
    buckets = vocab.get("hash_buckets").getAsLong();
  }

  static long oovId(String lower, long nVocab, long buckets) {
    byte[] in = lower.getBytes(StandardCharsets.UTF_8), d = new byte[8];
    Blake2bDigest h = new Blake2bDigest(64); h.update(in, 0, in.length); h.doFinal(d, 0);
    return 1 + nVocab + Long.remainderUnsigned(ByteBuffer.wrap(d).order(ByteOrder.LITTLE_ENDIAN).getLong(), buckets);
  }

  /** One window of syllables: {punct logits [T*6], case logits [T*5]}. */
  float[][] run(List<String> sylls) throws OrtException {
    int T = sylls.size();
    long[] ids = new long[T], chr = new long[T * MAX_CHARS];
    float[] cmask = new float[T * MAX_CHARS], feats = new float[T * 4], mask = new float[T];
    Arrays.fill(mask, 1f);
    for (int t = 0; t < T; t++) {
      String s = sylls.get(t), low = lower(s), f = first(s);
      Long id = syll.get(low);
      ids[t] = id != null ? id : oovId(low, syll.size(), buckets);
      feats[t * 4] = has(DIGIT, s) ? 1 : 0;
      feats[t * 4 + 1] = has(NON_ALNUM, low) ? 1 : 0;
      feats[t * 4 + 2] = has(HAS_UPPER, f) && s.substring(f.length()).equals(low.substring(first(low).length())) ? 1 : 0;
      feats[t * 4 + 3] = len(s) > 1 && isUpper(s) ? 1 : 0;
      int[] cp = low.codePoints().limit(MAX_CHARS).toArray();
      for (int j = 0; j < cp.length; j++) {
        chr[t * MAX_CHARS + j] = chars.getOrDefault(Character.toString(cp[j]), 0L);
        cmask[t * MAX_CHARS + j] = 1f;
      }
    }
    try (OnnxTensor a = OnnxTensor.createTensor(env, LongBuffer.wrap(ids), new long[]{1, T});
         OnnxTensor b = OnnxTensor.createTensor(env, LongBuffer.wrap(chr), new long[]{1, T, MAX_CHARS});
         OnnxTensor c = OnnxTensor.createTensor(env, FloatBuffer.wrap(cmask), new long[]{1, T, MAX_CHARS});
         OnnxTensor d = OnnxTensor.createTensor(env, FloatBuffer.wrap(feats), new long[]{1, T, 4});
         OnnxTensor e = OnnxTensor.createTensor(env, FloatBuffer.wrap(mask), new long[]{1, T, 1});
         OrtSession.Result r = session.run(Map.of("syll_ids", a, "char_ids", b, "char_mask", c, "feats", d, "mask", e))) {
      return new float[][]{floats(r, "punct_logits", T * 6), floats(r, "case_logits", T * 5)};
    }
  }
  static float[] floats(OrtSession.Result r, String name, int n) {
    float[] out = new float[n];
    ((OnnxTensor) r.get(name).get()).getFloatBuffer().get(out);
    return out;
  }

  int[][] predictWindows(List<String> sylls, float minMargin, int[] caseNow, float endBias) throws OrtException {
    int n = sylls.size();
    int[] pIds = new int[n], cIds = new int[n];
    for (int s = 0; n > 0; s += WINDOW - 2 * CONTEXT) {
      int e = Math.min(s + WINDOW, n), lo = s == 0 ? 0 : CONTEXT, hi = e == n ? e - s : WINDOW - CONTEXT;
      float[][] out = run(sylls.subList(s, e));
      float[] P = out[0], C = out[1];
      if (e == n) P[(e - s - 1) * 6] += endBias;
      for (int t = lo; t < hi; t++) {
        int p = argmax(P, t * 6, 6), c = argmax(C, t * 5, 5), now = caseNow == null ? -1 : caseNow[s + t];
        pIds[s + t] = minMargin > 0 && P[t * 6 + p] - P[t * 6] < minMargin ? 0 : p;
        cIds[s + t] = now >= 0 && C[t * 5 + c] - C[t * 5 + now] < CASED_MIN_MARGIN ? now : c;
      }
      if (e == n) break;
    }
    return new int[][]{pIds, cIds};
  }

  /** With 3 or more hesitation sounds the model reads the line without them. */
  int[][] predictLabels(List<String> sylls, float minMargin, int[] caseNow, float endBias) throws OrtException {
    int n = sylls.size();
    boolean[] kept = new boolean[n];
    List<Integer> keep = new ArrayList<>();
    for (int k = 0; k < n; k++) {
      kept[k] = !(k > 0 && FILLERS.contains(lower(sylls.get(k))) && !NOT_FILLER_AFTER.contains(lower(sylls.get(k - 1))));
      if (kept[k]) keep.add(k);
    }
    if (n - keep.size() < MIN_FILLERS) return predictWindows(sylls, minMargin, caseNow, endBias);
    int[][] r = predictWindows(keep.stream().map(sylls::get).toList(), minMargin,
        caseNow == null ? null : keep.stream().mapToInt(k -> caseNow[k]).toArray(), endBias);
    int[] pIds = new int[n], cIds = new int[n];
    for (int a = 0; a < keep.size(); a++) { pIds[keep.get(a)] = r[0][a]; cIds[keep.get(a)] = r[1][a]; }
    int last = keep.get(keep.size() - 1);
    for (int k = 1; k < last; k++)
      if (!kept[k] && (pIds[k - 1] == 2 || pIds[k - 1] >= 4) && kept[k - 1] && kept[k + 1]) pIds[k] = 1;
    if (last < n - 1 && pIds[last] != 0) { pIds[n - 1] = pIds[last]; pIds[last] = 1; }
    return new int[][]{pIds, cIds};
  }

  /** Are these lines one paragraph with soft line breaks? Cheap rules first, then the model at the line ends. */
  boolean softWrapped(String[] lines) throws OrtException {
    int n = lines.length, items = 0, open = 0, small = 0;
    boolean anyUpper = false, anyNotUpper = false;
    if (n < 2 || isVerse(lines)) return false;
    for (int i = 0; i < n; i++) {
      anyUpper |= has(HAS_UPPER, lines[i]);
      anyNotUpper |= !upper(lines[i]).equals(lines[i]);
      if (i == 0) continue;
      if (LIST.matcher(lines[i]).lookingAt()) items++;
      if (endsWith(rstrip(lines[i - 1]), ".?!:;…”\"")) continue;
      open++;
      String ch = first(lstrip(lines[i]));
      if (has(HAS_LOWER, ch) || has(DIGIT, ch)) small++;
    }
    boolean cased = anyUpper && anyNotUpper;
    if (items * 10 >= n || open == 0 || cased && small * 2 < open) return false;
    List<String> cores = new ArrayList<>();
    List<Integer> ends = new ArrayList<>();
    for (String line : lines) {
      List<Span> add = syllableSpans(line, protectedSpans(line));
      if (!add.isEmpty() && !cores.isEmpty()) ends.add(cores.size() - 1);
      for (Span sp : add) cores.add(sp.core());
      if (cores.size() > WRAP_SYLLABLES) break;
    }
    int size = Math.min(cores.size(), WRAP_SYLLABLES);
    ends.removeIf(k -> k >= size - 1);
    if (ends.isEmpty()) return false;
    float[] P = run(cores.subList(0, size))[0];
    double[] fit = cased ? WRAP_CASED : WRAP_LOWER;
    double sum = 0;
    for (int k : ends) {
      double max = P[k * 6 + argmax(P, k * 6, 6)], total = 0;
      for (int j = 0; j < 6; j++) total += Math.exp(P[k * 6 + j] - max);
      sum += Math.exp(P[k * 6] - max) / total - fit[0];
    }
    return sum >= fit[1];
  }

  public String restore(String text) throws OrtException { return restore(text, "restore", null, false, null); }

  /** mode: restore, preserve or stream; capitalizeFirst null = not in stream mode; joinLines null = automatic. */
  public String restore(String text, String mode, Boolean capitalizeFirst, boolean ensureFinalPeriod, Boolean joinLines) throws OrtException {
    boolean stream = mode.equals("stream");
    if (!stream && !mode.equals("restore") && !mode.equals("preserve")) throw new IllegalArgumentException("unknown mode: " + mode);
    boolean capital = capitalizeFirst != null ? capitalizeFirst : !stream, period = ensureFinalPeriod && !stream;
    if (stream && joinLines == null) joinLines = false;
    text = Normalizer.normalize(text, Normalizer.Form.NFC);
    List<String> blocks = new ArrayList<>();  // prose at even places, text to copy at odd places
    int pos = 0;
    for (Matcher m = BREAK.matcher(text); m.find(); pos = m.end()) { blocks.add(text.substring(pos, m.start())); blocks.add(m.group()); }
    blocks.add(text.substring(pos));
    int filled = 0;
    boolean marked = false;
    for (int i = 0; i < blocks.size(); i += 2) { if (!blank(blocks.get(i))) filled++; marked |= has(HAS_MARK, blocks.get(i)); }
    StringBuilder out = new StringBuilder();
    for (int i = 0; i < blocks.size(); i++) {
      String block = blocks.get(i);
      if (i % 2 == 1 || blank(block)) { out.append(block); continue; }
      boolean joined = joinLines != null ? joinLines : softWrapped(block.replaceAll("^\\n+|\\n+\\z", "").split("\n", -1));
      String[] parts = joined ? new String[]{block} : block.split("\n", -1);
      boolean many = filled > 1 || Arrays.stream(parts).filter(p -> !blank(p)).count() > 1;
      for (int k = 0; k < parts.length; k++) {
        if (k > 0) out.append('\n');
        float bias = !many ? 0 : LINE_END_NONE_BIAS + (marked && isUpper(first(lstrip(parts[k]))) ? PUNCTUATED_MIN_MARGIN : 0);
        out.append(blank(parts[k]) ? parts[k] : restoreLine(parts[k], mode, capital, period, bias));
      }
    }
    return out.toString();
  }

  String restoreLine(String line, String mode, boolean capitalizeFirst, boolean ensureFinalPeriod, float endBias) throws OrtException {
    List<int[]> prot = protectedSpans(line);
    List<Span> spans = syllableSpans(line, prot);
    int n = spans.size();
    if (n == 0) return line;
    List<String> cores = spans.stream().map(Span::core).toList(), low = cores.stream().map(CunCapu::lower).toList();
    String[] trails = new String[n];
    boolean[] isCaps = new boolean[n], inner = new boolean[n];
    boolean punctuated = false;
    int alpha = 0, capped = 0, caps = 0, innerCount = 0, words = 0;
    for (int i = 0; i < n; i++) {
      Span sp = spans.get(i);
      Matcher m = DETACHED.matcher(line).region(sp.tokenEnd(), line.length());
      trails[i] = line.substring(sp.coreEnd(), sp.tokenEnd()) + (m.lookingAt() ? m.group(1) : "");
      punctuated |= has(MARK, trails[i]);
      boolean letter = has(ALPHA, sp.core()), longer = len(sp.core()) > 1;
      if (letter) alpha++;
      if (letter && !sp.core().equals(low.get(i))) capped++;
      if (letter && longer) words++;
      if (isCaps[i] = longer && isUpper(sp.core())) caps++;
      if (inner[i] = hasInnerCapital(sp.core())) innerCount++;
    }
    if (innerCount > 1 && innerCount * 2 > words) Arrays.fill(inner, false);
    boolean keepCaps = caps > 0 && caps * 2 <= alpha;
    int[] caseNow = null;
    if (punctuated && capped > 0 && capped * 2 <= alpha) {
      caseNow = new int[n];
      for (int i = 0; i < n; i++) {
        caseNow[i] = -1;
        for (int lab = 4; lab >= 0; lab--) if (applyCase(low.get(i), lab).equals(cores.get(i))) caseNow[i] = lab;
      }
    }
    int[][] ids = predictLabels(cores, punctuated ? PUNCTUATED_MIN_MARGIN : 0, caseNow, endBias);
    List<int[]> quotes = new ArrayList<>();
    for (Matcher m = QUOTES.matcher(line); m.find();) quotes.add(new int[]{m.start(), m.end()});
    Set<Integer> protectedStarts = new HashSet<>();
    for (int[] p : prot) protectedStarts.add(p[0]);

    StringBuilder sb = new StringBuilder();
    boolean prevTerminal = false, intact = true;
    String deferred = "";
    int pos = 0, q = 0, k = 0;
    for (int i = 0; i < n; i++) {
      Span sp = spans.get(i);
      boolean last = i == n - 1;
      boolean keep = sp.verbatim() || inner[i] || !mode.equals("restore") && !sp.core().equals(low.get(i)) || keepCaps && isCaps[i];
      String core = keep ? sp.core() : applyCase(low.get(i), ids[1][i]);
      if (!(sp.verbatim() || inner[i] || DIGIT_UNIT.matcher(sp.core()).lookingAt()) && (prevTerminal || i == 0 && capitalizeFirst)) core = upperFirstAlpha(core);
      String mark = has(MARK, trails[i]) ? "" : PUNCT[ids[0][i]];
      while (q < quotes.size() && quotes.get(q)[1] < sp.tokenEnd()) q++;
      if (matchAt(NO_MARK_BEFORE, line, sp.tokenEnd()) || q < quotes.size() && quotes.get(q)[0] < sp.tokenEnd()) mark = "";
      while (k < prot.size() && prot.get(k)[0] < sp.coreEnd()) k++;
      if (has(TERMINAL, mark) && k < prot.size() && prot.get(k)[0] < (last ? line.length() : spans.get(i + 1).tokenStart())) {
        deferred = mark;
        mark = "";
      }
      if (protectedStarts.contains(sp.tokenEnd()) || mode.equals("stream") && last) mark = "";
      prevTerminal = has(TERMINAL, mark) || has(TERMINAL, trails[i]);
      intact &= lower(core).equals(low.get(i));
      sb.append(line, pos, sp.coreStart()).append(core);
      pos = sp.coreEnd();
      if (!mark.isEmpty()) { sb.append(line, pos, sp.tokenEnd()).append(mark); pos = sp.tokenEnd(); }
    }
    String out = sb.append(line, pos, line.length()).toString();
    if (!deferred.isEmpty() && mode.equals("restore") && !endsWith(rstrip(out), ".,;:?!")) out = appendMark(out, deferred);
    if (ensureFinalPeriod && !endsWith(rstrip(out), ".?!")) out = appendMark(out, ".");
    int from = 0;
    for (int[] p : prot) {
      int at = out.indexOf(line.substring(p[0], p[1]), from);
      intact &= at >= 0;
      from = at + p[1] - p[0];
    }
    if (intact) return out;
    Span sp = spans.get(0);  // never return changed content: only the first letter
    return capitalizeFirst && !(sp.verbatim() || inner[0] || DIGIT_UNIT.matcher(sp.core()).lookingAt())
        ? line.substring(0, sp.coreStart()) + upperFirstAlpha(sp.core()) + line.substring(sp.coreEnd()) : line;
  }
}
