//! Folds a `biz_run_event` stream, already ordered by `event_seq`, into final run and task state; mirrors `dibaso_workflows.replayer._project_events_py` and touches no clock, RNG or I/O.

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

#[derive(Deserialize)]
struct EventRow {
    event_seq: i64,
    event_type: String,
    node_key: Option<String>,
    error_code: Option<String>,
}

#[derive(Serialize)]
struct Projection {
    final_run_status: &'static str,
    final_task_statuses: BTreeMap<String, &'static str>,
    last_error_codes: BTreeMap<String, String>,
    last_event_seq: i64,
    event_count: usize,
}

fn task_status(event_type: &str) -> Option<&'static str> {
    Some(match event_type {
        "TASK_QUEUED" => "QUEUED",
        "TASK_RUNNING" => "RUNNING",
        "TASK_COMPLETED" => "COMPLETED",
        "TASK_FAILED" => "FAILED",
        "TASK_TIMED_OUT" => "TIMED_OUT",
        "TASK_CANCELED" => "CANCELED",
        "TASK_APPROVED" => "APPROVED",
        "TASK_WAITING_INPUT" => "WAITING_INPUT",
        "TASK_WAITING_APPROVAL" => "WAITING_APPROVAL",
        "TASK_RETRY_WAIT" => "RETRY_WAIT",
        _ => return None,
    })
}

fn run_status(tasks: &BTreeMap<String, &str>) -> &'static str {
    let any = |set: &[&str]| tasks.values().any(|s| set.contains(s));
    if tasks.is_empty() {
        "QUEUED"
    } else if tasks
        .values()
        .all(|s| ["COMPLETED", "APPROVED"].contains(s))
    {
        "COMPLETED"
    } else if any(&["FAILED", "TIMED_OUT", "CANCELED"]) {
        "FAILED"
    } else if any(&["WAITING_INPUT", "WAITING_APPROVAL", "RETRY_WAIT"]) {
        "WAITING"
    } else if any(&["RUNNING"]) {
        "RUNNING"
    } else {
        "QUEUED"
    }
}

pub fn project_events(events_json: &str) -> Result<String, serde_json::Error> {
    let events: Vec<EventRow> = serde_json::from_str(events_json)?;
    let event_count = events.len();
    let mut tasks = BTreeMap::new();
    let mut last_error_codes = BTreeMap::new();
    let mut last_event_seq = 0;
    for event in events {
        last_event_seq = event.event_seq;
        let (Some(node), Some(status)) = (event.node_key, task_status(&event.event_type)) else {
            continue;
        };
        match event.error_code.filter(|code| !code.is_empty()) {
            Some(code) => last_error_codes.insert(node.clone(), code),
            None => last_error_codes.remove(&node),
        };
        tasks.insert(node, status);
    }
    serde_json::to_string(&Projection {
        final_run_status: run_status(&tasks),
        final_task_statuses: tasks,
        last_error_codes,
        last_event_seq,
        event_count,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn folds_statuses_and_error_codes() {
        assert_eq!(
            project_events("[]").unwrap(),
            r#"{"final_run_status":"QUEUED","final_task_statuses":{},"last_error_codes":{},"last_event_seq":0,"event_count":0}"#
        );
        let events = r#"[
            {"event_seq":1,"event_type":"TASK_FAILED","node_key":"b","error_code":"X1"},
            {"event_seq":2,"event_type":"TASK_COMPLETED","node_key":"a"},
            {"event_seq":3,"event_type":"RUN_STARTED","node_key":"a","error_code":"X2"},
            {"event_seq":4,"event_type":"TASK_QUEUED","node_key":null}
        ]"#;
        assert_eq!(
            project_events(events).unwrap(),
            r#"{"final_run_status":"FAILED","final_task_statuses":{"a":"COMPLETED","b":"FAILED"},"last_error_codes":{"b":"X1"},"last_event_seq":4,"event_count":4}"#
        );
    }

    #[test]
    fn empty_error_code_clears_and_attempt_no_is_ignored() {
        let events = r#"[
            {"event_seq":1,"event_type":"TASK_FAILED","node_key":"a","error_code":"X1"},
            {"event_seq":2,"event_type":"TASK_QUEUED","node_key":"a","error_code":"","attempt_no":null}
        ]"#;
        assert!(project_events(events)
            .unwrap()
            .contains(r#""last_error_codes":{}"#));
    }
}
