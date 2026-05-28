// dibaso_rust (PyO3 module)
//
// Thin bindings layer. Keep business/compute logic in dibaso_rust_core.

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyDict;

pub mod logging;

/// Example binding: sum of squares 0..n (parallel in Rust)
#[pyfunction]
fn sum_squares(n: u64) -> PyResult<u128> {
    Ok(dibaso_rust_core::sum_squares(n))
}

/// Normalize master-data contact fields.
#[pyfunction]
#[pyo3(signature = (*, country_code, street_line, postal_code, city, first_name, last_name, place_aliases=None))]
fn normalize_contact(
    py: Python<'_>,
    country_code: &str,
    street_line: &str,
    postal_code: &str,
    city: &str,
    first_name: &str,
    last_name: &str,
    place_aliases: Option<std::collections::HashMap<String, String>>,
) -> PyResult<Py<PyDict>> {
    let resolver = place_aliases.map(|m| {
        let mut r = dibaso_rust_core::HashMapPlaceResolver::new();
        for (key, canonical) in &m {
            if let Some((alias, cc)) = key.split_once(':') {
                r.insert(alias, cc, canonical, None);
            }
        }
        r
    });
    let resolver_ref = resolver
        .as_ref()
        .map(|r| r as &dyn dibaso_rust_core::PlaceAliasResolver);

    let n = dibaso_rust_core::normalize_contact_with_resolver(
        country_code,
        street_line,
        postal_code,
        city,
        first_name,
        last_name,
        resolver_ref,
    );

    let d = PyDict::new(py);
    d.set_item("country_code", n.country_code)?;
    d.set_item("postal_code", n.postal_code)?;
    d.set_item("city", n.city)?;
    d.set_item("street_line", n.street_line)?;
    d.set_item("first_name_key", n.first_name_key)?;
    d.set_item("last_name_key", n.last_name_key)?;
    d.set_item("full_name_key", n.full_name_key)?;
    d.set_item("phonetic_tokens", n.phonetic_tokens)?;
    d.set_item("address_hash", n.address_hash)?;
    d.set_item("surname_norm", n.surname_norm)?;
    d.set_item("given_names_norm", n.given_names_norm)?;
    let tokens: Vec<_> = n.given_name_tokens.iter().map(|t| {
        let td = PyDict::new(py);
        td.set_item("token", &t.token).unwrap();
        td.set_item("is_initial", t.is_initial).unwrap();
        td
    }).collect();
    d.set_item("given_name_tokens", tokens)?;
    d.set_item("title", n.title)?;
    d.set_item("surname_cologne", n.surname_cologne)?;
    d.set_item("backend", "rust")?;
    Ok(d.unbind())
}

// ── R01 phonetic ────────────────────────────────────────────────────────────
#[pyfunction]
fn encode_soundex(s: &str) -> String {
    dibaso_rust_core::phonetic::soundex(s)
}

#[pyfunction]
fn encode_metaphone(s: &str) -> String {
    dibaso_rust_core::phonetic::metaphone(s)
}

#[pyfunction]
fn encode_cologne(s: &str) -> String {
    dibaso_rust_core::cologne_phonetic(s)
}

#[pyfunction]
fn batch_encode_phonetic(items: Vec<String>, algo: &str) -> Vec<String> {
    dibaso_rust_core::phonetic::batch_encode(&items, algo)
}

// ── R02 matching ────────────────────────────────────────────────────────────
#[pyfunction]
fn levenshtein(a: &str, b: &str) -> usize {
    dibaso_rust_core::matching::levenshtein(a, b)
}

#[pyfunction]
fn jaro_winkler(a: &str, b: &str) -> f64 {
    dibaso_rust_core::matching::jaro_winkler(a, b)
}

#[pyfunction]
fn levenshtein_similarity(a: &str, b: &str) -> f64 {
    dibaso_rust_core::matching::levenshtein_similarity(a, b)
}

#[pyfunction]
fn score_candidates(query: &str, candidates: Vec<String>, algo: &str) -> Vec<(usize, f64)> {
    dibaso_rust_core::matching::score_candidates(query, &candidates, algo)
}

#[pyfunction]
fn top_k_candidates(query: &str, candidates: Vec<String>, algo: &str, k: usize) -> Vec<(usize, f64)> {
    dibaso_rust_core::matching::top_k_candidates(query, &candidates, algo, k)
}

// ── R03 canonical / etag ────────────────────────────────────────────────────
#[pyfunction]
fn canonical_json(input: &str) -> PyResult<String> {
    dibaso_rust_core::canonical::canonical_json(input)
        .map_err(|e| PyValueError::new_err(format!("invalid json: {e}")))
}

#[pyfunction]
fn etag_sha256(input: &str) -> PyResult<String> {
    dibaso_rust_core::canonical::etag_sha256(input)
        .map_err(|e| PyValueError::new_err(format!("invalid json: {e}")))
}

// ── R05 sandbox scanner ─────────────────────────────────────────────────────
#[pyfunction]
fn sandbox_scan_source(
    py: Python<'_>,
    source: &str,
    forbidden_imports: Vec<String>,
    forbidden_call_suffixes: Vec<Vec<String>>,
    forbidden_builtins: Vec<String>,
) -> PyResult<Vec<Py<PyDict>>> {
    let raw = dibaso_rust_core::sandbox::scan_source(
        source,
        &forbidden_imports,
        &forbidden_call_suffixes,
        &forbidden_builtins,
    );
    let _ = py;
    let mut out = Vec::with_capacity(raw.len());
    for v in raw {
        let d = PyDict::new(py);
        d.set_item("line", v.line)?;
        d.set_item("col", v.col)?;
        d.set_item("rule", v.rule)?;
        d.set_item("detail", v.detail)?;
        out.push(d.unbind());
    }
    Ok(out)
}

// ── R06 redaction ───────────────────────────────────────────────────────────
#[pyfunction]
#[pyo3(signature = (payload, sensitive_keys, mode="mask", preview_chars=4))]
fn redact_json(payload: &str, sensitive_keys: Vec<String>, mode: &str, preview_chars: usize) -> PyResult<String> {
    dibaso_rust_core::redact::redact_json(payload, &sensitive_keys, mode, preview_chars)
        .map_err(|e| PyValueError::new_err(format!("invalid json: {e}")))
}

// ── R09 workflow projection ─────────────────────────────────────────────────
#[pyfunction]
fn project_workflow_events(events_json: &str) -> PyResult<String> {
    dibaso_rust_core::workflow_projection::project_events(events_json)
        .map_err(|e| PyValueError::new_err(format!("invalid json: {e}")))
}

#[pymodule]
fn dibaso_rust(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(sum_squares, m)?)?;
    m.add_function(wrap_pyfunction!(normalize_contact, m)?)?;
    m.add_function(wrap_pyfunction!(logging::format_json_log_record, m)?)?;

    m.add_function(wrap_pyfunction!(encode_soundex, m)?)?;
    m.add_function(wrap_pyfunction!(encode_metaphone, m)?)?;
    m.add_function(wrap_pyfunction!(encode_cologne, m)?)?;
    m.add_function(wrap_pyfunction!(batch_encode_phonetic, m)?)?;

    m.add_function(wrap_pyfunction!(levenshtein, m)?)?;
    m.add_function(wrap_pyfunction!(jaro_winkler, m)?)?;
    m.add_function(wrap_pyfunction!(levenshtein_similarity, m)?)?;
    m.add_function(wrap_pyfunction!(score_candidates, m)?)?;
    m.add_function(wrap_pyfunction!(top_k_candidates, m)?)?;

    m.add_function(wrap_pyfunction!(canonical_json, m)?)?;
    m.add_function(wrap_pyfunction!(etag_sha256, m)?)?;

    m.add_function(wrap_pyfunction!(sandbox_scan_source, m)?)?;
    m.add_function(wrap_pyfunction!(redact_json, m)?)?;
    m.add_function(wrap_pyfunction!(project_workflow_events, m)?)?;
    Ok(())
}
