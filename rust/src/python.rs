//! Python module `cuncapu._core`; `src/cuncapu/__init__.py` has the classes that people use.
use crate::{find_model, Options, Restorer, Result, CASE_LABELS, PUNCT_LABELS};
use cun_core::unicode;
use pyo3::exceptions::{PyFileNotFoundError, PyRuntimeError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::PyDict;
use std::path::{Path, PathBuf};
use std::sync::Mutex;

/// `idle`: working memories that no thread uses now.
#[pyclass(frozen)]
struct Model { model: Restorer, idle: Mutex<Vec<Restorer>> }

impl Model {
    /// Without the lock of the interpreter, so that Python threads run side by side.
    fn run<T: Send>(&self, py: Python<'_>, job: impl FnOnce(&mut Restorer) -> Result<T> + Send) -> PyResult<T> {
        py.detach(|| {
            let mut own = self.idle.lock().unwrap().pop().unwrap_or_else(|| self.model.clone());
            let out = job(&mut own);
            self.idle.lock().unwrap().push(own);
            out
        }).map_err(|e| PyRuntimeError::new_err(e.0))
    }
}

#[pymethods]
impl Model {
    #[new]
    fn new(py: Python<'_>, model_path: Option<PathBuf>, model_dir: Option<PathBuf>, bundled: PathBuf) -> PyResult<Self> {
        let file = find_model(model_path.as_deref(), model_dir.as_deref(), Some(&bundled)).map_err(|e| PyFileNotFoundError::new_err(e.0))?;
        let model = py.detach(|| Restorer::load(file)).map_err(|e| PyRuntimeError::new_err(e.0))?;
        Ok(Model { model, idle: Mutex::default() })
    }

    /// Every text on its own, on `threads` threads.
    fn restore(&self, py: Python<'_>, texts: Vec<String>, mode: &str, capitalize_first: Option<bool>, ensure_final_period: bool, join_lines: Option<bool>, threads: usize) -> PyResult<Vec<String>> {
        let mode = mode.parse().map_err(|e: crate::Error| PyValueError::new_err(e.0))?;
        let opt = Options { mode, capitalize_first, ensure_final_period, join_lines };
        self.run(py, |m| if let [text] = &texts[..] { Ok(vec![m.restore(text, &opt)?]) } else { m.restore_batch(&texts, &opt, threads) })
    }

    fn tag(&self, py: Python<'_>, text: &str) -> PyResult<Vec<(String, &'static str, &'static str)>> {
        Ok(self.run(py, |m| m.tag(text))?.into_iter().map(|t| (t.syllable, t.punct, t.case)).collect())
    }

    fn info<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        let (i, d) = (self.model.model_info().map_err(|e| PyRuntimeError::new_err(e.0))?, PyDict::new(py));
        d.set_item("model_path", i.model_path.to_string_lossy())?;
        d.set_item("bytes", i.bytes)?;
        d.set_item("sha256", i.sha256)?;
        d.set_item("vocab_size", i.vocab_size)?;
        d.set_item("hash_buckets", i.hash_buckets)?;
        d.set_item("punct_labels", PUNCT_LABELS)?;
        d.set_item("case_labels", CASE_LABELS)?;
        Ok(d)
    }
}

#[pyfunction]
fn nfc(text: &str) -> String { unicode::nfc(text).into_owned() }
#[pyfunction]
fn main(py: Python<'_>, args: Vec<String>, bundled: PathBuf) -> u8 { py.detach(|| crate::cli::main(args, Some(Path::new(&bundled)))) }

#[pymodule]
fn _core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add("__version__", env!("CARGO_PKG_VERSION"))?;
    m.add("PUNCT_LABELS", PUNCT_LABELS)?;
    m.add("CASE_LABELS", CASE_LABELS)?;
    m.add_class::<Model>()?;
    m.add_function(wrap_pyfunction!(nfc, m)?)?;
    m.add_function(wrap_pyfunction!(main, m)?)
}
