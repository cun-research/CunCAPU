//! Compares logits with those that scripts/logits.py wrote from ONNX Runtime:
//!   logits <model.onnx> <cases.bin> [portable|avx2|...]
use cun_core::{Isa, Net, Scratch, Syllable};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let a: Vec<String> = std::env::args().collect();
    let isa: Isa = a.get(3).map_or("best", String::as_str).parse()?;
    let net = Net::load_for(&std::fs::read(&a[1])?, isa)?;
    let v: Vec<f32> = std::fs::read(&a[2])?.chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]])).collect();
    let mut at = 0;
    let mut take = |n: usize| { at += n; &v[at - n..at] };
    let (cases, feats) = (take(1)[0] as usize, take(1)[0] as usize);
    let (mut same, mut labels, mut rows, mut worst) = (0, 0, 0, 0f32);
    for _ in 0..cases {
        let (t, mut s) = (take(1)[0] as usize, Scratch::default());
        let x: Vec<(usize, Vec<usize>, Vec<f32>)> = (0..t).map(|_| {
            let (id, n) = (take(1)[0] as usize, take(1)[0] as usize);
            (id, take(16)[..n].iter().map(|c| *c as usize).collect(), take(feats).to_vec())
        }).collect();
        let keys: Vec<String> = (0..t).map(|k| k.to_string()).collect();
        let keys: Vec<&str> = keys.iter().map(String::as_str).collect();
        let heads = net.run(&mut s, &keys, &|k| { let (id, chars, feats) = x[k.parse::<usize>().unwrap()].clone(); Syllable { id, chars, feats } })?;
        for h in heads {
            let want = take(h.len());
            let n = h.len() / t;
            for (g, w) in h.chunks(n).zip(want.chunks(n)) {
                let top = |r: &[f32]| (0..n).fold(0, |b, i| if r[i] > r[b] { i } else { b });
                rows += 1;
                same += usize::from(g == w);
                labels += usize::from(top(g) != top(w));
                for (g, w) in g.iter().zip(w) { worst = worst.max((g - w).abs()); }
            }
        }
    }
    println!("{isa:?}: {cases} cases, {rows} rows, {same} equal bit for bit, {labels} other labels, largest difference {worst}");
    Ok(())
}
