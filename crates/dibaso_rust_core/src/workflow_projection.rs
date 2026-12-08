//! R09 — Workflow event projection (deterministic zone, native helper).
//!
//! Pure fold from a sequence of `biz_run_event` rows to a `RunStateEnvelope`-
//! shaped projection. Detailed design: see
//! `_devel/archive/151_R09_workflow_event_projection_plan.yaml` (rejected 2026-05-28 — retained as parity oracle).
//!
//! Invariants:
//! * Input is sorted by `event_seq` ascending. The caller (Python scheduler)
//!   is responsible for ordering — Rust does NOT re-sort.
//! * Output bytes are stable for identical input bytes (canonical key order
//!   guaranteed by the explicit struct ordering below).
//! * No clock, RNG, or I/O is touched.
//!
//! Event-type → TaskStatus mapping mirrors
//! `dibaso_workflows.replayer._EVENT_TO_STATUS`.

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

#[derive(Debug, Deserialize)]
pub struct EventRow {
    pub event_seq: i64,
    pub event_type: String,
    pub node_key: Option<String>,
    #[serde(default)]
    pub error_code: Option<String>,
}

#[derive(Debug, Serialize)]
pub struct RunStateProjection {
    pub final_run_status: String,
    pub final_task_statuses: BTreeMap<String, String>,
    pub last_error_codes: BTreeMap<String, String>,
    pub last_event_seq: i64,
    pub event_count: i64,
}

fn event_to_status(event_type: &str) -> Option<&'static str> {
    match event_type {
        "TASK_QUEUED" => Some("QUEUED"),
        "TASK_RUNNING" => Some("RUNNING"),
        "TASK_COMPLETED" => Some("COMPLETED"),
        "TASK_FAILED" => Some("FAILED"),
        "TASK_TIMED_OUT" => Some("TIMED_OUT"),
        "TASK_CANCELED" => Some("CANCELED"),
        "TASK_APPROVED" => Some("APPROVED"),
        "TASK_WAITING_INPUT" => Some("WAITING_INPUT"),
        "TASK_WAITING_APPROVAL" => Some("WAITING_APPROVAL"),
        "TASK_RETRY_WAIT" => Some("RETRY_WAIT"),
        _ => None,
    }
}

const TERMINAL_OK: &[&str] = &["COMPLETED", "APPROVED"];
const TERMINAL_FAIL: &[&str] = &["FAILED", "TIMED_OUT", "CANCELED"];
const WAITING: &[&str] = &["WAITING_INPUT", "WAITING_APPROVAL", "RETRY_WAIT"];

fn derive_run_status(task_statuses: &BTreeMap<String, String>) -> &'static str {
    if task_statuses.is_empty() {
        return "QUEUED";
    }
    let all_terminal_ok = task_statuses
        .values()
        .all(|s| TERMINAL_OK.iter().any(|t| t == s));
    if all_terminal_ok {
        return "COMPLETED";
    }
    let any_fail = task_statuses
        .values()
        .any(|s| TERMINAL_FAIL.iter().any(|t| t == s));
    if any_fail {
        return "FAILED";
    }
    let any_waiting = task_statuses
        .values()
        .any(|s| WAITING.iter().any(|t| t == s));
    if any_waiting {
        return "WAITING";
    }
    let any_running = task_statuses.values().any(|s| s == "RUNNING");
    if any_running {
        return "RUNNING";
    }
    "QUEUED"
}

/// Project an ordered event stream into final run/task state.
pub fn project_events(events_json: &str) -> Result<String, serde_json::Error> {
    let events: Vec<EventRow> = serde_json::from_str(events_json)?;
    let mut task_statuses: BTreeMap<String, String> = BTreeMap::new();
    let mut last_error_codes: BTreeMap<String, String> = BTreeMap::new();
    let mut last_seq = 0i64;
    let count = events.len() as i64;
    for e in &events {
        last_seq = e.event_seq;
        let Some(nk) = e.node_key.as_ref() else { continue };
        if let Some(status) = event_to_status(&e.event_type) {
            task_statuses.insert(nk.clone(), status.to_string());
            if let Some(code) = e.error_code.as_ref().filter(|c| !c.is_empty()) {
                last_error_codes.insert(nk.clone(), code.clone());
            } else {
                last_error_codes.remove(nk);
            }
        }
    }
    let final_run_status = derive_run_status(&task_statuses).to_string();
    let projection = RunStateProjection {
        final_run_status,
        final_task_statuses: task_statuses,
        last_error_codes,
        last_event_seq: last_seq,
        event_count: count,
    };
    serde_json::to_string(&projection)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn empty_yields_queued() {
        let s = project_events("[]").unwrap();
        assert!(s.contains("\"final_run_status\":\"QUEUED\""));
    }

    #[test]
    fn completed_when_all_ok() {
        let events = r#"[
            {"event_seq":1,"event_type":"TASK_QUEUED","node_key":"a"},
            {"event_seq":2,"event_type":"TASK_COMPLETED","node_key":"a"}
        ]"#;
        let s = project_events(events).unwrap();
        assert!(s.contains("\"final_run_status\":\"COMPLETED\""));
        assert!(s.contains("\"a\":\"COMPLETED\""));
    }

    #[test]
    fn failed_with_error_code_kept() {
        let events = r#"[
            {"event_seq":1,"event_type":"TASK_QUEUED","node_key":"a"},
            {"event_seq":2,"event_type":"TASK_FAILED","node_key":"a","error_code":"X1"}
        ]"#;
        let s = project_events(events).unwrap();
        assert!(s.contains("\"X1\""));
        assert!(s.contains("\"final_run_status\":\"FAILED\""));
    }

    #[test]
    fn empty_error_code_clears_and_attempt_no_is_ignored() {
        let events = r#"[
            {"event_seq":1,"event_type":"TASK_FAILED","node_key":"a","error_code":"X1"},
            {"event_seq":2,"event_type":"TASK_QUEUED","node_key":"a","error_code":"","attempt_no":null}
        ]"#;
        assert!(project_events(events).unwrap().contains("\"last_error_codes\":{}"));
    }
}
