//! Stage 4's result frame built natively (calc 1.49.11): the columns of
//! `pd.DataFrame(results)`, `results` being the list of row dicts the
//! workers return.
//!
//! pandas builds that frame by copying every value into a 2-D object array
//! (`lib.dicts_to_array`) and then converting each column back
//! (`convert_object_array`: `lib.maybe_convert_objects`, then the
//! datetime / string inference).  For a column whose every value is an
//! exact Python `float`, that conversion gives a float64 array holding each
//! float's own bits; every exact `bool`, a bool array; every exact `int`
//! that fits in 64 bits, an int64 array.  Those three are built here
//! directly.  Every other column (strings, `None`, a mix of types) comes
//! back as its values in row order, and calc hands those to pandas' own
//! `convert_object_array`, so the inference that decides their dtype is
//! pandas' and nobody else's.
//!
//! Refused (None, and calc builds the frame with pandas): no rows, a row
//! that is not an exact dict, or rows whose keys are not the first row's
//! keys in the first row's order (the records path would union them).
//! Evidence that the frame is pandas' own is `rust/es_core/records_ab.py`
//! on whole cells under pandas 2 and 3, never this comment.

use pyo3::prelude::*;
use pyo3::types::{PyBool, PyByteArray, PyDict, PyFloat, PyInt, PyList};

#[derive(Clone, Copy, PartialEq)]
enum Kind {
    Unset,
    F,
    I,
    B,
    O,
}

fn kind_of(v: &Bound<'_, PyAny>) -> Kind {
    if v.is_exact_instance_of::<PyFloat>() {
        Kind::F
    } else if v.is_exact_instance_of::<PyBool>() {
        Kind::B
    } else if v.is_exact_instance_of::<PyInt>() {
        if v.extract::<i64>().is_ok() { Kind::I } else { Kind::O }
    } else {
        Kind::O
    }
}

/// `records_columns(rows)` -> None, or (keys, kinds, columns): `kinds[j]`
/// 0 float64 (a bytearray of little-endian doubles), 1 bool (a bytearray of
/// 0/1), 2 int64 (a bytearray of little-endian i64), 3 any other column (a
/// list of its values in row order).
#[pyfunction]
pub fn records_columns<'py>(py: Python<'py>, rows: &Bound<'py, PyList>)
    -> PyResult<Option<(Bound<'py, PyList>, Vec<u8>, Bound<'py, PyList>)>> {
    let n = rows.len();
    if n == 0 {
        return Ok(None);
    }
    let first = rows.get_item(0)?;
    let Ok(first) = first.downcast_exact::<PyDict>() else { return Ok(None) };
    let keys: Vec<Bound<'py, PyAny>> = first.keys().iter().collect();
    let ncol = keys.len();
    // pass 1: every row has the first row's keys in its order; each
    // column's kind
    let mut kinds = vec![Kind::Unset; ncol];
    for r in rows.iter() {
        let Ok(d) = r.downcast_exact::<PyDict>() else { return Ok(None) };
        if d.len() != ncol {
            return Ok(None);
        }
        for (j, (k, v)) in d.iter().enumerate() {
            if !k.is(&keys[j]) && !k.eq(&keys[j])? {
                return Ok(None);
            }
            let kv = kind_of(&v);
            kinds[j] = match kinds[j] {
                Kind::Unset => kv,
                Kind::O => Kind::O,
                kc if kc == kv => kc,
                _ => Kind::O,
            };
        }
    }
    // pass 2: the columns
    let mut fbuf: Vec<Vec<f64>> = kinds.iter().map(|k| if *k == Kind::F { Vec::with_capacity(n) } else { Vec::new() }).collect();
    let mut ibuf: Vec<Vec<i64>> = kinds.iter().map(|k| if *k == Kind::I { Vec::with_capacity(n) } else { Vec::new() }).collect();
    let mut bbuf: Vec<Vec<u8>> = kinds.iter().map(|k| if *k == Kind::B { Vec::with_capacity(n) } else { Vec::new() }).collect();
    let mut obuf: Vec<Vec<Bound<'py, PyAny>>> = kinds.iter().map(|k| if *k == Kind::O { Vec::with_capacity(n) } else { Vec::new() }).collect();
    for r in rows.iter() {
        let d = r.downcast_exact::<PyDict>()?;
        for (j, (_k, v)) in d.iter().enumerate() {
            match kinds[j] {
                Kind::F => fbuf[j].push(v.downcast_exact::<PyFloat>()?.value()),
                Kind::I => ibuf[j].push(v.extract::<i64>()?),
                Kind::B => bbuf[j].push(v.downcast_exact::<PyBool>()?.is_true() as u8),
                _ => obuf[j].push(v),
            }
        }
    }
    #[cfg(feature = "planted_records_defect")]
    if let Some(c) = fbuf.iter_mut().find(|c| !c.is_empty()) {
        c[0] = f64::from_bits(c[0].to_bits() ^ 1);
    }
    let out = PyList::empty(py);
    let mut codes = Vec::with_capacity(ncol);
    for j in 0..ncol {
        match kinds[j] {
            Kind::F => {
                let bytes: Vec<u8> = fbuf[j].iter().flat_map(|x| x.to_le_bytes()).collect();
                out.append(PyByteArray::new(py, &bytes))?;
                codes.push(0u8);
            }
            Kind::B => {
                out.append(PyByteArray::new(py, &bbuf[j]))?;
                codes.push(1u8);
            }
            Kind::I => {
                let bytes: Vec<u8> = ibuf[j].iter().flat_map(|x| x.to_le_bytes()).collect();
                out.append(PyByteArray::new(py, &bytes))?;
                codes.push(2u8);
            }
            _ => {
                out.append(PyList::new(py, std::mem::take(&mut obuf[j]))?)?;
                codes.push(3u8);
            }
        }
    }
    Ok(Some((PyList::new(py, keys)?, codes, out)))
}
