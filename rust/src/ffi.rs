//! C interface of the library (.so, .dll) for programs in other languages. Texts are UTF-8 and end with a zero byte.
use crate::{Isa, Options, Restorer};
use std::ffi::{c_char, CStr, CString};
use std::ptr::null_mut;

unsafe fn text<'a>(p: *const c_char) -> Option<&'a str> { if p.is_null() { None } else { CStr::from_ptr(p).to_str().ok() } }

/// Loads a model file or the folder with it. Null: no such model. Give it back with `cuncapu_free`.
/// # Safety
/// `path` is null or a C string.
#[no_mangle]
pub unsafe extern "C" fn cuncapu_load(path: *const c_char) -> *mut Restorer {
    text(path).and_then(|p| Restorer::load(p).ok()).map_or(null_mut(), |r| Box::into_raw(Box::new(r)))
}

/// `cuncapu_load` with the bytes of the two files, for places without a file system.
/// # Safety
/// Both pointers lead to as many bytes as their length says.
#[no_mangle]
pub unsafe extern "C" fn cuncapu_from_bytes(onnx: *const u8, onnx_len: usize, vocab: *const u8, vocab_len: usize) -> *mut Restorer {
    if onnx.is_null() || vocab.is_null() { return null_mut(); }
    let (onnx, vocab) = (std::slice::from_raw_parts(onnx, onnx_len), std::slice::from_raw_parts(vocab, vocab_len));
    Restorer::from_bytes(onnx, vocab, Isa::detect()).map_or(null_mut(), |m| Box::into_raw(Box::new(m)))
}

/// Memory of the WebAssembly module for the texts and files that JavaScript hands over.
#[cfg(target_arch = "wasm32")]
#[no_mangle]
pub extern "C" fn cuncapu_alloc(len: usize) -> *mut u8 { Box::into_raw(vec![0u8; len].into_boxed_slice()).cast() }

/// # Safety
/// `at` and `len` belong to one call of `cuncapu_alloc`.
#[cfg(target_arch = "wasm32")]
#[no_mangle]
pub unsafe extern "C" fn cuncapu_dealloc(at: *mut u8, len: usize) { drop(Box::from_raw(std::ptr::slice_from_raw_parts_mut(at, len))); }

/// The text with marks and capitals. `mode`: "restore" (also null), "preserve" or "stream". Null: an error.
/// Give it back with `cuncapu_free_text`. One thread at a time per model.
/// # Safety
/// `model` is null or comes from `cuncapu_load`; `input` and `mode` are null or C strings.
#[no_mangle]
pub unsafe extern "C" fn cuncapu_restore(model: *mut Restorer, input: *const c_char, mode: *const c_char) -> *mut c_char {
    let (Some(model), Some(input), Ok(mode)) = (model.as_mut(), text(input), text(mode).unwrap_or("restore").parse()) else { return null_mut() };
    model.restore(input, &Options { mode, ..Options::default() }).ok().and_then(|t| CString::new(t).ok()).map_or(null_mut(), CString::into_raw)
}

/// # Safety
/// `model` is null or comes from `cuncapu_load` and is not used again.
#[no_mangle]
pub unsafe extern "C" fn cuncapu_free(model: *mut Restorer) { if !model.is_null() { drop(Box::from_raw(model)); } }

/// # Safety
/// `text` is null or comes from `cuncapu_restore` and is not used again.
#[no_mangle]
pub unsafe extern "C" fn cuncapu_free_text(text: *mut c_char) { if !text.is_null() { drop(CString::from_raw(text)); } }

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bad_input_gives_null() {
        unsafe {
            assert!(cuncapu_load(null_mut()).is_null());
            assert!(cuncapu_load(c"no such model".as_ptr()).is_null());
            assert!(cuncapu_restore(null_mut(), c"a".as_ptr(), null_mut()).is_null());
            cuncapu_free(null_mut());
            cuncapu_free_text(null_mut());
        }
    }
}
