use serde::Serialize;
use serde_json::json;

#[derive(Serialize)]
pub struct LogRecord<'a> {
    pub timestamp: &'a str,
    pub level: &'a str,
    pub logger: &'a str,
    pub event: &'a str,
    pub message: &'a str,
    pub service: &'a str,
    pub version: &'a str,
    pub environment: &'a str,
    pub request_id: Option<&'a str>,
    pub trace_id: Option<&'a str>,
    pub route: Option<&'a str>,
    pub method: Option<&'a str>,
    pub principal_type: Option<&'a str>,
    pub status_code: Option<u16>,
    pub duration_ms: Option<f64>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub payload: Option<serde_json::Value>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub exc_info: Option<&'a str>,
}

pub fn format_json_log(record: &LogRecord) -> String {
    serde_json::to_string(record).unwrap()
}
