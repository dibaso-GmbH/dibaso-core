use pyo3::prelude::*;
use pyo3::types::PyDict;
use serde_json::Value;

#[pyfunction]
#[pyo3(signature = (timestamp, level, logger_name, event, message, service, version, environment, request_id=None, trace_id=None, route=None, method=None, principal_type=None, status_code=None, duration_ms=None, payload=None, exc_info=None))]
pub fn format_json_log_record(
    py: Python<'_>,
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
    payload: Option<String>, // We pass payload as a JSON string and parse it, or pass as dict and convert to Value. Easiest is to let python do json.dumps on the inner payload, but wait, if it's already a dict we serialize it all together.
    exc_info: Option<&str>,
) -> PyResult<String> {
    
    let parsed_payload: Option<Value> = if let Some(p) = payload {
        serde_json::from_str(&p).ok()
    } else {
        None
    };

    let record = dibaso_rust_core::logging::LogRecord {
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
        payload: parsed_payload,
        exc_info,
    };
    
    Ok(dibaso_rust_core::logging::format_json_log(&record))
}
