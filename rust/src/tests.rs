//! The rules around the model: here the model gives the labels that a test wants.
use super::*;
use std::cell::{Cell, RefCell};

type Labels = fn(usize, usize) -> (usize, usize);
thread_local! {
    /// Labels (mark, case) of syllable k of n that the model reads, and their lead over all others.
    static LABELS: Cell<(Labels, f32)> = const { Cell::new((|_, _| (0, 0), 9.0)) };
    static SEEN: RefCell<Vec<String>> = const { RefCell::new(vec![]) };
}

/// In place of the numbers of the model.
pub fn labels(sylls: &[&str], _: &[f32], _: &[f32]) -> (Vec<f32>, Vec<f32>) {
    SEEN.with_borrow_mut(|seen| seen.push(sylls.join(" ")));
    let ((labels, by), n) = (LABELS.get(), sylls.len());
    let (mut p, mut c) = (vec![0.0; n * 6], vec![0.0; n * 5]);
    for k in 0..n {
        let (punct, case) = labels(k, n);
        (p[k * 6 + punct], c[k * 5 + case]) = (by, by);
    }
    (p, c)
}

fn fake(breaks: bool, labels: Labels, by: f32) -> Restorer {
    let mut r = Restorer::load("../models/cun-capu-lite.onnx").unwrap();
    Arc::get_mut(&mut r.model).unwrap().breaks = breaks;
    LABELS.set((labels, by));
    SEEN.take();
    r
}

fn check(labels: Labels, cases: &[(&str, &str)]) {
    for breaks in [false, true] {
        let mut r = fake(breaks, labels, 9.0);
        for (text, expected) in cases { assert_eq!(r.restore(text, &Options::default()).unwrap(), *expected); }
    }
}

#[test]
fn case_rules() {
    let cases = [
        // capitals inside of a word are there on purpose, also at the start of a sentence
        ("tôi dùng YouTube, GitHub và macOS", "Tôi dùng YouTube, GitHub và macOS"),
        ("mẹ mua NaCl rồi. iPhone hỏng", "Mẹ mua NaCl rồi. iPhone hỏng"),
        ("iOS 17", "iOS 17"), ("eBay là gì", "eBay là gì"),
        // all capitals and random case are repaired
        ("HÔM NAY TRỜI ĐẸP", "Hôm nay trời đẹp"), ("hÔm nAy tRời đẹp", "Hôm nay trời đẹp"),
        // a number with its unit starts a sentence as it is, the number of a list does not
        ("50kg gạo", "50kg gạo"), ("8h30 sáng họp. 10h về", "8h30 sáng họp. 10h về"),
        ("1.mở máy", "1.Mở máy"), ("1,5kg thịt. 10-15kg gạo", "1,5kg thịt. 10-15kg gạo"),
        ("µm là đơn vị", "µm là đơn vị"), // "Μ" is another letter
        // a mark that stands alone ends a sentence too
        ("hôm nay trời đẹp . tôi đi chơi", "Hôm nay trời đẹp . Tôi đi chơi"),
        ("trời đẹp\u{a0}. tôi đi", "Trời đẹp\u{a0}. Tôi đi"),
    ];
    check(|_, _| (0, 0), &cases);
    check(|_, _| (0, 0), &cases.map(|c| (c.1, c.1)));
}

#[test]
fn mark_rules() {
    check(|_, _| (1, 0), &[
        ("trời đẹp . tôi vui !", "Trời, đẹp . Tôi, vui !"),
        ("cái gì ??? thật à", "Cái, gì ??? Thật, à,"),
        ("đẹp\u{a0}! ở mỹ\u{a0}(florida)", "Đẹp\u{a0}! Ở, mỹ\u{a0}(florida),"),
        // the token ends where the URL or address starts, and gets no mark
        ("vào link:https://youtu.be/AbCdE xem", "Vào, link:https://youtu.be/AbCdE xem,"),
        ("đặt url=https://a.vn/B nhé", "Đặt, url=https://a.vn/B nhé,"),
        ("gửi email:hr@Company.com nhé", "Gửi, email:hr@Company.com nhé,"),
        ("ở florida (mỹ) rồi", "Ở, florida (mỹ), rồi,"),
        ("học bài — mai thi – rồi - nghỉ", "Học, bài — mai, thi – rồi - nghỉ,"),
    ]);
}

#[test]
fn quote_rules() {
    check(|_, _| (1, 1), &[
        ("nói \"hà nội đẹp\" rồi", "Nói, \"Hà Nội Đẹp\" Rồi,"),
        ("nói “hà nội đẹp” rồi", "Nói, “Hà Nội Đẹp” Rồi,"),
        // literals: ASCII only, or next to { } [ ] = or '":'
        ("bấm \"save as\" đi", "Bấm, \"save as\" Đi,"),
        ("là {\"tên\": \"hà nội\", \"số\": \"một\"}", "Là, {\"tên\": \"hà nội\", \"số\": \"một\"}"),
        ("gán [\"hà nội\"] đi", "Gán, [\"hà nội\"] Đi,"),
        ("biến=\"hà nội\" đi", "Biến=\"hà nội\" Đi,"),
    ]);
}

#[test]
fn a_line_that_would_lose_letters_stays() {
    check(|_, _| (1, 2), &[("đi straße này", "Đi straße này"), ("đi xa", "ĐI, XA,")]);
}

#[test]
fn line_ends_are_kept() {
    // a final mark goes behind the URL: before "\r", and not behind another mark
    check(|_, _| (2, 0), &[("xem https://a.vn/x\r\nxem https://a.vn/x rồi:", "Xem https://a.vn/x.\r\nXem https://a.vn/x rồi:")]);
    let mut r = fake(false, |_, _| (0, 0), 9.0);
    assert_eq!(r.restore("xin chào\r\n", &Options { ensure_final_period: true, ..Options::default() }).unwrap(), "Xin chào.\r\n");
    assert_eq!(r.restore("một\r\nhai\r\n\r\nba", &Options { join_lines: Some(true), ..Options::default() }).unwrap(), "Một\r\nhai\r\n\r\nBa");
}

#[test]
fn code_blocks_and_subtitle_times_are_copied() {
    let code = "```sh\npip install cuncapu\n\n# xong\n```";
    let srt = "1\r\n00:00:01,000 --> 00:00:03,000\r\nxin chào\r\n\r\n2\r\n00:00:04,000 --> 00:00:06,000\r\ntạm biệt";
    for breaks in [false, true] {
        let mut r = fake(breaks, |_, _| (2, 0), 9.0);
        for join_lines in [None, Some(true), Some(false)] {
            let opt = Options { join_lines, ..Options::default() };
            assert_eq!(r.restore(&format!("chạy lệnh\n{code}\nrồi mở tệp"), &opt).unwrap(), format!("Chạy. Lệnh.\n{code}\nRồi. Mở. Tệp."));
            assert_eq!(r.restore(srt, &opt).unwrap(), srt.replace("xin chào", "Xin. Chào.").replace("tạm biệt", "Tạm. Biệt."));
        }
    }
}

#[test]
fn the_model_reads_line_breaks() {
    let text = "thơ\nmột dòng\n\nhai\n- ba\n1. bốn";
    fake(true, |_, _| (0, 0), 9.0).restore(text, &Options::default()).unwrap();
    assert_eq!(SEEN.take(), ["thơ \n một dòng \n\n hai \n- ba \n- 1 bốn"]);
    fake(false, |_, _| (0, 0), 9.0).restore("thơ\nmột dòng", &Options::default()).unwrap();
    assert_eq!(SEEN.take(), ["thơ", "một dòng"]);
    // a sentence goes on over the line break, unless a mark or a blank line without a mark says something else
    let out = fake(true, |_, _| (0, 0), 9.0).restore("đi\nhọc.\nrồi về", &Options::default()).unwrap();
    assert_eq!(out, "Đi\nhọc.\nRồi về");
}

#[test]
fn a_new_mark_needs_a_clear_margin() {
    let mut r = fake(false, |_, _| (1, 0), 2.0); // less than PUNCTUATED_MIN_MARGIN
    assert_eq!(r.restore("đẹp . đi chơi", &Options::default()).unwrap(), "Đẹp . Đi chơi");
    assert_eq!(r.restore("đẹp đi chơi", &Options::default()).unwrap(), "Đẹp, đi, chơi,");
    // the end of a line that is restored alone: LINE_END_NONE_BIAS
    let mut r = fake(false, |_, _| (2, 0), 1.5);
    assert_eq!(r.restore("đi chơi", &Options::default()).unwrap(), "Đi. Chơi.");
    assert_eq!(r.restore("đi chơi\nđi học", &Options::default()).unwrap(), "Đi. Chơi\nĐi. Học");
    assert_eq!(r.restore("Đi chơi", &Options { mode: Mode::Stream, ..Options::default() }).unwrap(), "Đi. Chơi");
}

#[test]
fn case_on_purpose_changes_only_with_a_clear_margin() {
    for (by, expected) in [(2.9, "Tôi gặp anh Nam, rồi về."), (3.1, "Tôi gặp anh nam, rồi về.")] {
        let mut r = fake(false, |_, _| (0, 0), by);
        assert_eq!(r.restore("Tôi gặp anh Nam, rồi về.", &Options::default()).unwrap(), expected);
        assert_eq!(r.restore("Tôi Gặp Anh Nam, rồi về.", &Options::default()).unwrap(), "Tôi gặp anh nam, rồi về.");
    }
}

#[test]
fn many_fillers_do_not_reach_the_model() {
    let mut r = fake(false, |k, n| (2 * usize::from(k + 1 == n), 0), 9.0);
    let read = |r: &mut Restorer, text: &str| {
        let sylls: Vec<&str> = text.split(' ').collect();
        r.predict_labels(&sylls, &vec![0.0; sylls.len()], &vec![None; sylls.len()], 0.0).unwrap().0
    };
    assert_eq!(read(&mut r, "ừ tôi ờ nghĩ ừm là được ờ"), [0, 0, 0, 0, 0, 0, 1, 2]);
    read(&mut r, "tôi ờ nghĩ ừm thế"); // fewer than MIN_FILLERS
    assert_eq!(SEEN.take(), ["ừ tôi nghĩ là được", "tôi ờ nghĩ ừm thế"]);
}

#[test]
fn windows_cover_every_syllable_once_and_with_context() {
    // the model marks what is too near to an end of its window
    let mut r = fake(false, |k, n| (usize::from(k < CONTEXT || k + CONTEXT >= n), 0), 9.0);
    for n in [0, 1, 2047, 2048, 2049, 5200] {
        let (p, c) = r.predict_windows(&vec!["đi"; n], &vec![0.0; n], &vec![None; n], 0.0).unwrap();
        let expected: Vec<usize> = (0..n).map(|k| usize::from(k < CONTEXT || k + CONTEXT >= n)).collect();
        assert!(p == expected && c.len() == n, "{n}");
        assert!(SEEN.take().iter().all(|s| s.split(' ').count() <= WINDOW));
    }
}

#[test]
fn long_lines_are_read_in_linear_time() {
    let start = std::time::Instant::now();
    let text = "xem https://a.vn/x rồi nói \"abc\" nhé ".repeat(4000);
    assert_eq!(syllable_spans(&text, &protected_spans(&text)).len(), 16000);
    assert!(protected_spans(&"a".repeat(200_000)).is_empty());
    assert!(start.elapsed().as_secs() < 5);
}
