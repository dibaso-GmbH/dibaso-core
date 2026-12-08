//! PyO3 module `dibaso_rust`: thin wrappers over `dibaso_rust_core`, imported only through the Python facades.

use dibaso_rust_core::{
    canonical, logging, matching, phonetic, redact, sandbox, workflow_projection,
};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyDict;
use std::collections::HashMap;

fn invalid_json(e: serde_json::Error) -> PyErr {
    PyValueError::new_err(format!("invalid json: {e}"))
}

#[pyfunction]
fn sum_squares(n: u64) -> u128 {
    dibaso_rust_core::sum_squares(n)
}

/// Returns the normalised contact as a dict; `place_aliases` maps `ALIAS:CC` to the canonical city.
#[pyfunction]
#[pyo3(signature = (*, country_code, street_line, postal_code, city, first_name, last_name, place_aliases=None))]
fn normalize_contact<'py>(
    py: Python<'py>,
    country_code: &str,
    street_line: &str,
    postal_code: &str,
    city: &str,
    first_name: &str,
    last_name: &str,
    place_aliases: Option<HashMap<String, String>>,
) -> PyResult<Bound<'py, PyDict>> {
    let n = dibaso_rust_core::normalize_contact(
        country_code,
        street_line,
        postal_code,
        city,
        first_name,
        last_name,
        &place_aliases.unwrap_or_default(),
    );
    let tokens = n
        .given_name_tokens
        .iter()
        .map(|t| {
            let token = PyDict::new(py);
            token.set_item("token", &t.token)?;
            token.set_item("is_initial", t.is_initial)?;
            Ok(token)
        })
        .collect::<PyResult<Vec<_>>>()?;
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
    d.set_item("given_name_tokens", tokens)?;
    d.set_item("title", n.title)?;
    d.set_item("surname_cologne", n.surname_cologne)?;
    d.set_item("backend", "rust")?;
    Ok(d)
}

/// `payload` is a JSON text; it is dropped when it does not parse.
#[pyfunction]
#[pyo3(signature = (timestamp, level, logger_name, event, message, service, version, environment, request_id=None, trace_id=None, route=None, method=None, principal_type=None, status_code=None, duration_ms=None, payload=None, exc_info=None))]
fn format_json_log_record(
    timestamp: &str,
    level: &str,
    logger_name: &str,
    event: &str,
    message: &str,
    service: &str,
    version: &str,
    environment: &str,
    request_id: Option<&str>,
    trace_id: Option<&str>,
    route: Option<&str>,
    method: Option<&str>,
    principal_type: Option<&str>,
    status_code: Option<u16>,
    duration_ms: Option<f64>,
    payload: Option<&str>,
    exc_info: Option<&str>,
) -> String {
    logging::format_json_log(&logging::LogRecord {
        timestamp,
        level,
        logger: logger_name,
        event,
        message,
        service,
        version,
        environment,
        request_id,
        trace_id,
        route,
        method,
        principal_type,
        status_code,
        duration_ms,
        payload: payload.and_then(|p| serde_json::from_str(p).ok()),
        exc_info,
    })
}

#[pyfunction]
fn encode_soundex(s: &str) -> String {
    phonetic::soundex(s)
}

#[pyfunction]
fn encode_metaphone(s: &str) -> String {
    phonetic::metaphone(s)
}

#[pyfunction]
fn encode_cologne(s: &str) -> String {
    phonetic::cologne(s)
}

#[pyfunction]
fn batch_encode_phonetic(items: Vec<String>, algo: &str) -> Vec<String> {
    phonetic::batch_encode(&items, algo)
}

#[pyfunction]
fn levenshtein(a: &str, b: &str) -> usize {
    matching::levenshtein(a, b)
}

#[pyfunction]
fn jaro_winkler(a: &str, b: &str) -> f64 {
    matching::jaro_winkler(a, b)
}

#[pyfunction]
fn levenshtein_similarity(a: &str, b: &str) -> f64 {
    matching::normalized_levenshtein(a, b)
}

#[pyfunction]
fn score_candidates(query: &str, candidates: Vec<String>, algo: &str) -> Vec<(usize, f64)> {
    matching::score_candidates(query, &candidates, algo)
}

#[pyfunction]
fn top_k_candidates(
    query: &str,
    candidates: Vec<String>,
    algo: &str,
    k: usize,
) -> Vec<(usize, f64)> {
    matching::top_k_candidates(query, &candidates, algo, k)
}

#[pyfunction]
fn canonical_json(input: &str) -> PyResult<String> {
    canonical::canonical_json(input).map_err(invalid_json)
}

#[pyfunction]
fn etag_sha256(input: &str) -> PyResult<String> {
    canonical::etag_sha256(input).map_err(invalid_json)
}

/// Returns one `{line, col, rule, detail}` dict per violation.
#[pyfunction]
fn sandbox_scan_source(
    py: Python<'_>,
    source: &str,
    forbidden_imports: Vec<String>,
    forbidden_call_suffixes: Vec<Vec<String>>,
    forbidden_builtins: Vec<String>,
) -> PyResult<Vec<Py<PyDict>>> {
    sandbox::scan_source(
        source,
        &forbidden_imports,
        &forbidden_call_suffixes,
        &forbidden_builtins,
    )
    .into_iter()
    .map(|v| {
        let d = PyDict::new(py);
        d.set_item("line", v.line)?;
        d.set_item("col", v.col)?;
        d.set_item("rule", v.rule)?;
        d.set_item("detail", v.detail)?;
        Ok(d.unbind())
    })
    .collect()
}

#[pyfunction]
#[pyo3(signature = (payload, sensitive_keys, mode="mask", preview_chars=4))]
fn redact_json(
    payload: &str,
    sensitive_keys: Vec<String>,
    mode: &str,
    preview_chars: usize,
) -> PyResult<String> {
    redact::redact_json(payload, &sensitive_keys, mode, preview_chars).map_err(invalid_json)
}

#[pyfunction]
fn project_workflow_events(events_json: &str) -> PyResult<String> {
    workflow_projection::project_events(events_json).map_err(invalid_json)
}

#[pymodule]
fn dibaso_rust(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(sum_squares, m)?)?;
    m.add_function(wrap_pyfunction!(normalize_contact, m)?)?;
    m.add_function(wrap_pyfunction!(format_json_log_record, m)?)?;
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
