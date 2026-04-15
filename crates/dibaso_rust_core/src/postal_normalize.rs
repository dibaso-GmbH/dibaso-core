//! libpostal-backed address text normalization.
//!
//! This module is only compiled when the `libpostal` Cargo feature is enabled.
//! libpostal data files (~2 GB) must be downloaded before use — see
//! `scripts/download_libpostal_data.sh`.
//!
//! libpostal handles:
//! - abbreviation expansion (Str. → Strasse, Rd. → Road, Av. → Avenue)
//! - punctuation and casing normalization
//! - multilingual address forms
//!
//! libpostal does NOT handle:
//! - place exonyms (Genf ↔ Genève) — use PlaceAliasResolver for that
//! - semantic street equivalence (Rhonestrasse = Rue du Rhône) — that's
//!   a business-domain alias, not address normalization

use postal::expand;
use std::sync::Once;

static INIT: Once = Once::new();
static mut INIT_OK: bool = false;

/// Ensure libpostal is initialized (one-time, thread-safe).
fn ensure_init() {
    INIT.call_once(|| {
        // SAFETY: libpostal_setup is called exactly once.
        // The expand module handles its own internal threading.
        let ok = expand::setup();
        unsafe {
            INIT_OK = ok;
        }
        if !ok {
            eprintln!(
                "WARNING: libpostal setup failed. \
                 Is libpostal data installed? See scripts/download_libpostal_data.sh"
            );
        }
    });
}

/// Try to normalize a street address using libpostal's expand_address.
///
/// Returns the best (shortest) expansion, uppercased, or `None` if
/// libpostal is not available or produces no expansions.
///
/// The input should already be canonical-token'd (ASCII, uppercased).
pub fn try_normalize_street(street: &str) -> Option<String> {
    if street.is_empty() {
        return None;
    }
    ensure_init();
    if !unsafe { INIT_OK } {
        return None;
    }

    let expansions = expand::expand_address(street);
    if expansions.is_empty() {
        return None;
    }

    // Pick the shortest expansion as the most canonical form.
    // libpostal may return multiple variants; the shortest is typically
    // the most normalized (abbreviations expanded, redundancy removed).
    expansions
        .into_iter()
        .min_by_key(|e| e.len())
        .map(|e| e.to_uppercase())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_libpostal_init() {
        ensure_init();
        // If libpostal data is installed, INIT_OK is true.
        // If not, this test still passes — it just verifies no panic.
    }

    #[test]
    fn test_empty_input() {
        assert_eq!(try_normalize_street(""), None);
    }

    // These tests only produce meaningful results when libpostal data
    // is installed. They verify the code path, not exact output.

    #[test]
    fn test_street_normalization() {
        if !unsafe { INIT_OK } {
            return; // Skip if libpostal data not available
        }
        let result = try_normalize_street("RUE DU RHONE 42");
        assert!(result.is_some(), "libpostal should produce at least one expansion");
        let normalized = result.unwrap();
        assert!(normalized.contains("42"), "house number should be preserved");
    }

    #[test]
    fn test_abbreviation_expansion() {
        ensure_init();
        if !unsafe { INIT_OK } {
            return;
        }
        let result = try_normalize_street("BAHNHOFSTR 1");
        assert!(result.is_some());
    }
}
