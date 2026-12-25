//! cuncapu [options] < in.txt > out.txt      The same options and output as the Python command `cuncapu`.
use cun_core::text::{parallel, read_input, split_lines, Args};
use cun_core::unicode::is_space;
use crate::{Options, Restorer};
use std::io::Write;
use std::path::Path;

const HELP: &str = "cuncapu [--model-path FILE.onnx|DIR] [--model-dir DIR] [--mode restore|preserve|stream] [--threads N] [--no-capitalize-first]
        [--ensure-final-period] [--join-lines|--no-join-lines] [--json] [--version] [files; '-' = stdin] > out.txt";
const BLOCK_CHARS: usize = 100_000;

/// Big input in pieces that end at an empty line outside fenced code (without one: at 5 times the size).
fn blocks(lines: &[&str]) -> Vec<String> {
    let (mut out, mut start, mut size, mut fenced) = (vec![], 0, 0, false);
    for (i, line) in lines.iter().enumerate() {
        size += line.chars().count();
        fenced ^= line.trim_start_matches(is_space).starts_with("```");
        if size >= BLOCK_CHARS && (line.is_empty() && !fenced || size >= 5 * BLOCK_CHARS) {
            out.push(lines[start..=i].join("\n"));
            (start, size) = (i + 1, 0);
        }
    }
    if start < lines.len() { out.push(lines[start..].join("\n")); }
    out
}

/// The labels of a line as json.dumps() of Python writes them.
fn tags(own: &mut Restorer, line: &str) -> crate::Result<String> {
    let text = |s: &str| serde_json::to_string(s).map_err(|e| crate::Error(e.to_string()));
    let all = own.tag(line)?.iter().map(|t| Ok(format!("{{\"syllable\": {}, \"punct\": {}, \"case\": {}}}", text(&t.syllable)?, text(t.punct)?, text(t.case)?))).collect::<crate::Result<Vec<_>>>()?;
    Ok(format!("[{}]", all.join(", ")))
}

fn run(args: Vec<String>, bundled: Option<&Path>) -> Result<(), Box<dyn std::error::Error>> {
    let (mut opt, mut path, mut dir, mut threads, mut json, mut files) = (Options::default(), None, None, 0, false, vec![]);
    let mut args = Args::new(args);
    while let Some(a) = args.next() {
        match a.as_str() {
            "--model-path" => path = Some(args.value()?),
            "--model-dir" => dir = Some(args.value()?),
            "--mode" => opt.mode = args.value()?.parse()?,
            "--threads" => threads = args.value()?.parse()?,
            "--no-capitalize-first" => opt.capitalize_first = Some(false),
            "--ensure-final-period" => opt.ensure_final_period = true,
            "--join-lines" => opt.join_lines = Some(true),
            "--no-join-lines" => opt.join_lines = Some(false),
            "--json" => json = true,
            "--version" => { println!("cuncapu {}", env!("CARGO_PKG_VERSION")); return Ok(()); }
            "-h" | "--help" => { println!("{HELP}"); return Ok(()); }
            _ if a.starts_with('-') && a != "-" => return Err(format!("unknown option {a}\n{HELP}").into()),
            _ => files.push(a),
        }
    }
    let restorer = Restorer::load(crate::find_model(path.as_deref().map(Path::new), dir.as_deref().map(Path::new), bundled)?)?;
    if files.is_empty() { files.push("-".into()); }
    let texts = files.iter().map(|f| read_input(f)).collect::<Result<Vec<_>, _>>()?;
    let lines = texts.iter().map(|t| split_lines(t).into_iter().map(|l| if l.chars().all(is_space) { "" } else { l }).collect::<Vec<_>>());
    let out = if json {
        let lines: Vec<&str> = lines.flatten().collect();
        parallel(lines.len(), threads, || restorer.clone(), |own, k| if lines[k].is_empty() { Ok(String::new()) } else { tags(own, lines[k]) })?
    } else {
        restorer.restore_batch(&lines.flat_map(|l| blocks(&l)).collect::<Vec<_>>(), &opt, threads)?
    };
    let mut stdout = std::io::stdout().lock();
    stdout.write_all(out.join("\n").as_bytes())?;
    if !out.is_empty() { stdout.write_all(b"\n")?; }
    Ok(stdout.flush()?)
}

/// Runs the command; `bundled`: folder with the model to use when none is given. Returns the exit code.
pub fn main(args: Vec<String>, bundled: Option<&Path>) -> u8 {
    match run(args, bundled) {
        Ok(()) => 0,
        Err(e) if e.downcast_ref::<std::io::Error>().is_some_and(|e| e.kind() == std::io::ErrorKind::BrokenPipe) => 0, // `cuncapu x | head`
        Err(e) => { eprintln!("cuncapu: {e}"); 2 }
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn blocks_end_at_an_empty_line_outside_of_code() {
        let long = "x".repeat(super::BLOCK_CHARS);
        let lines = ["một hai ba", &long, "", "```", &long, "", "```", "", "năm"];
        assert_eq!(super::blocks(&lines), [lines[..3].join("\n"), lines[3..8].join("\n"), lines[8].to_string()]);
        assert_eq!(super::blocks(&[long.as_str(); 12]).iter().map(|b| b.split('\n').count()).collect::<Vec<_>>(), [5, 5, 2]);
        assert!(super::blocks(&[]).is_empty());
    }
}
