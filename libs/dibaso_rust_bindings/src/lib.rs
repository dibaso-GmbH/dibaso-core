//! dibaso_rust (PyO3 module)
//!
//! Thin bindings layer. Keep business/compute logic in dibaso_rust_core.

use pyo3::prelude::*;
use pyo3::types::PyDict;

/// Example binding: sum of squares 0..n (parallel in Rust)
#[pyfunction]
fn sum_squares(n: u64) -> PyResult<u128> {
    Ok(dibaso_rust_core::sum_squares(n))
}

/// Normalize master-data contact fields using the Rust hook interface.
///
/// This intentionally mirrors the public Python fallback interface so downstream projects
/// can swap the backend without changing their domain logic.
///
/// `place_aliases` is an optional dict mapping "ALIAS:CC" -> "CANONICAL" for city exonym
/// resolution (e.g. {"GENF:CH": "GENEVE"}). When provided, it is converted to a
/// HashMapPlaceResolver. When absent, city names pass through as canonical_token output.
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
    // Build resolver from the Python-provided alias dict (if any)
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
    // Convert NameToken structs into list of dicts for Python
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

#[pymodule]
fn dibaso_rust(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(sum_squares, m)?)?;
    m.add_function(wrap_pyfunction!(normalize_contact, m)?)?;
    Ok(())
}
