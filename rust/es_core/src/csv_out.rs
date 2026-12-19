//! Stage 4's result CSV written natively, BYTE-IDENTICAL to
//! `df.to_csv(path, index=False, lineterminator="\r\n")` under pandas 2.x.
//!
//! pandas formats each block by dtype and hands Python's `csv` writer the
//! text (`pandas.core.indexes.base.get_values_for_csv`):
//!   * float64: `values.astype(str)`, which is Python's `repr` of each float,
//!     with NaN written as `na_rep` (""), `inf`/`-inf` as themselves;
//!   * int64: `astype(str)`, the decimal digits;
//!   * bool: `astype(str)`, `True` / `False`;
//!   * object: each value as the csv module writes it (calc builds that text
//!     in Python, `_native_csv_columns`, and refuses any type it cannot name).
//! Every field, and the header, is quoted the way `csv.QUOTE_MINIMAL` quotes:
//! wrapped in `"` with inner quotes doubled when it holds `,`, `"`, `\r` or
//! `\n`.
//!
//! `repr` here is CPython's `float_repr_style = 'short'`: the shortest digit
//! string that reads back to the same double (Rust's `{:e}` gives exactly
//! those digits: shortest, and the closest of the shortest), laid out by
//! `format_float_short`'s 'r' rule: an exponent when `decpt <= -4` or
//! `decpt > 16`, at least two exponent digits with a sign, and `.0` on an
//! integral value written without one.  `verify_rust`-style evidence for it is
//! a byte comparison against pandas on whole cell frames and on random bit
//! patterns (rust/es_core/csv_ab.py), never this comment.

use pyo3::buffer::PyBuffer;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyList;
use std::fmt::Write as _;
use std::io::Write as _;

enum Col {
    F(*const f64),
    I(*const i64),
    B(*const u8),
    S(Vec<Vec<u8>>),
}

// The raw pointers are into numpy buffers the caller keeps alive (the
// `PyBuffer`s are held until the write returns) and are only ever read.
unsafe impl Send for Col {}
unsafe impl Sync for Col {}

/// Append CPython's `repr(x)` for a finite or infinite `x` (NaN is the
/// caller's: it writes nothing).
pub fn push_repr(out: &mut Vec<u8>, x: f64, tmp: &mut String) {
    if x.is_infinite() {
        out.extend_from_slice(if x > 0.0 { b"inf" } else { b"-inf" });
        return;
    }
    // Rust's `{:e}` gives the SHORTEST digits that read back to `x`, but when
    // several strings of that length do, not always the closest (fuzzing
    // found it on about 0.1% of random doubles, all at 16-17 digits).  CPython
    // takes the closest, which is the correctly rounded string of that length
    // (`{:.N$e}` is exact) whenever that one reads back; so take it when it
    // does, and Rust's otherwise.
    tmp.clear();
    write!(tmp, "{:e}", x).expect("formatting into a String");
    let short_len = tmp.bytes().take_while(|&c| c != b'e').filter(|c| c.is_ascii_digit()).count();
    if short_len > 1 {
        let mut alt = String::with_capacity(32);
        write!(alt, "{:.*e}", short_len - 1, x).expect("formatting into a String");
        if alt.parse::<f64>().map(|y| y.to_bits() == x.to_bits()).unwrap_or(false) {
            tmp.clear();
            tmp.push_str(&alt);
        }
    }
    let s = tmp.as_bytes();
    let (neg, s) = if s[0] == b'-' { (true, &s[1..]) } else { (false, s) };
    let e = s.iter().position(|&c| c == b'e').expect("{:e} has an exponent");
    let mut digits: [u8; 32] = [0; 32];
    let mut nd = 0usize;
    for &c in &s[..e] {
        if c != b'.' {
            digits[nd] = c;
            nd += 1;
        }
    }
    let exp: i32 = std::str::from_utf8(&s[e + 1..]).unwrap().parse().unwrap();
    let decpt = exp + 1;
    if neg {
        out.push(b'-');
    }
    if decpt <= -4 || decpt > 16 {
        out.push(digits[0]);
        if nd > 1 {
            out.push(b'.');
            out.extend_from_slice(&digits[1..nd]);
        }
        out.push(b'e');
        let x = decpt - 1;
        out.push(if x < 0 { b'-' } else { b'+' });
        let a = x.unsigned_abs();
        if a < 10 {
            out.push(b'0');
        }
        let mut b = itoa_buf();
        out.extend_from_slice(fmt_u64(a as u64, &mut b));
    } else if decpt <= 0 {
        out.extend_from_slice(b"0.");
        for _ in 0..(-decpt) {
            out.push(b'0');
        }
        out.extend_from_slice(&digits[..nd]);
    } else {
        let d = decpt as usize;
        if d >= nd {
            out.extend_from_slice(&digits[..nd]);
            for _ in nd..d {
                out.push(b'0');
            }
            #[cfg(not(feature = "planted_csv_defect"))]
            out.extend_from_slice(b".0");
        } else {
            out.extend_from_slice(&digits[..d]);
            out.push(b'.');
            out.extend_from_slice(&digits[d..nd]);
        }
    }
}

fn itoa_buf() -> [u8; 20] {
    [0; 20]
}

fn fmt_u64(mut v: u64, buf: &mut [u8; 20]) -> &[u8] {
    let mut i = buf.len();
    loop {
        i -= 1;
        buf[i] = b'0' + (v % 10) as u8;
        v /= 10;
        if v == 0 {
            break;
        }
    }
    &buf[i..]
}

fn push_i64(out: &mut Vec<u8>, v: i64) {
    if v < 0 {
        out.push(b'-');
    }
    let mut b = itoa_buf();
    out.extend_from_slice(fmt_u64(v.unsigned_abs(), &mut b));
}

/// `csv.QUOTE_MINIMAL` with `"` as quotechar and doublequote on.
fn push_field(out: &mut Vec<u8>, text: &[u8]) {
    if text.iter().any(|&c| c == b',' || c == b'"' || c == b'\r' || c == b'\n') {
        out.push(b'"');
        for &c in text {
            if c == b'"' {
                out.push(b'"');
            }
            out.push(c);
        }
        out.push(b'"');
    } else {
        out.extend_from_slice(text);
    }
}

fn write_rows(out: &mut Vec<u8>, cols: &[Col], lo: usize, hi: usize, eol: &[u8]) {
    let mut tmp = String::with_capacity(40);
    for r in lo..hi {
        for (j, c) in cols.iter().enumerate() {
            if j > 0 {
                out.push(b',');
            }
            // SAFETY: r < nrows, the length every buffer was checked to have.
            match c {
                Col::F(p) => {
                    let x = unsafe { *p.add(r) };
                    if !x.is_nan() {
                        push_repr(out, x, &mut tmp);
                    }
                }
                Col::I(p) => push_i64(out, unsafe { *p.add(r) }),
                Col::B(p) => out.extend_from_slice(if unsafe { *p.add(r) } != 0 { b"True" } else { b"False" }),
                Col::S(v) => push_field(out, &v[r]),
            }
        }
        out.extend_from_slice(eol);
    }
}

/// Write the frame: `header` the column names, `cols` one `(kind, data)` per
/// column in order (`"f"` a float64 buffer, `"i"` an int64 buffer, `"b"` a
/// uint8 view of a bool buffer, `"s"` a list of str already in the csv
/// module's text), every buffer C-contiguous and `nrows` long.  Returns the
/// bytes written.
#[pyfunction]
#[pyo3(signature = (path, header, cols, nrows, eol, threads=0))]
pub fn write_csv(py: Python<'_>, path: String, header: Vec<String>, cols: &Bound<'_, PyList>,
                 nrows: usize, eol: String, threads: usize) -> PyResult<u64> {
    if header.len() != cols.len() {
        return Err(PyValueError::new_err("header and cols differ in length"));
    }
    let mut keep_f: Vec<PyBuffer<f64>> = Vec::new();
    let mut keep_i: Vec<PyBuffer<i64>> = Vec::new();
    let mut keep_b: Vec<PyBuffer<u8>> = Vec::new();
    let mut parsed: Vec<Col> = Vec::with_capacity(cols.len());
    for item in cols.iter() {
        let (kind, data): (String, Bound<'_, PyAny>) = item.extract()?;
        match kind.as_str() {
            "f" | "i" | "b" => {
                macro_rules! take {
                    ($t:ty, $keep:ident, $variant:ident) => {{
                        let buf: PyBuffer<$t> = PyBuffer::get(&data)?;
                        if !buf.is_c_contiguous() || buf.item_count() != nrows {
                            return Err(PyValueError::new_err("a column buffer is not C-contiguous or not nrows long"));
                        }
                        let p = buf.buf_ptr() as *const $t;
                        $keep.push(buf);
                        parsed.push(Col::$variant(p));
                    }};
                }
                match kind.as_str() {
                    "f" => take!(f64, keep_f, F),
                    "i" => take!(i64, keep_i, I),
                    _ => take!(u8, keep_b, B),
                }
            }
            "s" => {
                let v: Vec<String> = data.extract()?;
                if v.len() != nrows {
                    return Err(PyValueError::new_err("a text column is not nrows long"));
                }
                parsed.push(Col::S(v.into_iter().map(String::into_bytes).collect()));
            }
            _ => return Err(PyValueError::new_err(format!("unknown column kind {kind:?}"))),
        }
    }
    let eol = eol.into_bytes();
    let n_threads = if threads > 0 {
        threads
    } else {
        std::thread::available_parallelism().map(|n| n.get()).unwrap_or(1)
    };
    let written = py.detach(|| -> std::io::Result<u64> {
        let f = std::fs::File::create(&path)?;
        let mut w = std::io::BufWriter::with_capacity(1 << 22, f);
        let mut total = 0u64;
        let mut head = Vec::new();
        for (j, h) in header.iter().enumerate() {
            if j > 0 {
                head.push(b',');
            }
            push_field(&mut head, h.as_bytes());
        }
        head.extend_from_slice(&eol);
        w.write_all(&head)?;
        total += head.len() as u64;
        const BATCH: usize = 1 << 16;
        let mut lo = 0usize;
        while lo < nrows {
            let hi = (lo + BATCH).min(nrows);
            let per = (hi - lo).div_ceil(n_threads).max(1);
            let parts: Vec<Vec<u8>> = std::thread::scope(|s| {
                let handles: Vec<_> = (lo..hi)
                    .step_by(per)
                    .map(|a| {
                        let b = (a + per).min(hi);
                        let (cols, eol) = (&parsed, &eol);
                        s.spawn(move || {
                            let mut out = Vec::with_capacity((b - a) * 1600);
                            write_rows(&mut out, cols, a, b, eol);
                            out
                        })
                    })
                    .collect();
                handles.into_iter().map(|h| h.join().expect("a csv writer thread panicked")).collect()
            });
            for p in &parts {
                w.write_all(p)?;
                total += p.len() as u64;
            }
            lo = hi;
        }
        w.flush()?;
        Ok(total)
    });
    drop((keep_f, keep_i, keep_b));
    written.map_err(|e| pyo3::exceptions::PyOSError::new_err(e.to_string()))
}

/// `repr(x)` of each float as this module writes it (NaN as ""), for tests.
#[pyfunction]
pub fn float_reprs(xs: Vec<f64>) -> Vec<String> {
    let mut tmp = String::new();
    xs.iter()
        .map(|&x| {
            let mut out = Vec::new();
            if !x.is_nan() {
                push_repr(&mut out, x, &mut tmp);
            }
            String::from_utf8(out).unwrap()
        })
        .collect()
}
