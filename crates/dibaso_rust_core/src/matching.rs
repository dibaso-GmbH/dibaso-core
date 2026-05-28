//! R02 — Fuzzy matching primitives.
//!
//! Built on `strsim` (SIMD-friendly). Re-released to the GIL during heavy
//! batch operations via the binding layer.

use rayon::prelude::*;
use strsim::{jaro_winkler as sjw, levenshtein as slev, normalized_levenshtein};

#[inline]
pub fn levenshtein(a: &str, b: &str) -> usize {
    slev(a, b)
}

#[inline]
pub fn jaro_winkler(a: &str, b: &str) -> f64 {
    sjw(a, b)
}

#[inline]
pub fn levenshtein_similarity(a: &str, b: &str) -> f64 {
    normalized_levenshtein(a, b)
}

/// Score `query` against every candidate. `algo` is one of
/// `"levenshtein" | "jaro_winkler"`. Returns `(index, score)` pairs in input
/// order. Higher score = better match; for raw Levenshtein the score is the
/// normalised similarity (1.0 - distance/max_len) so all algos are comparable.
pub fn score_candidates(query: &str, candidates: &[String], algo: &str) -> Vec<(usize, f64)> {
    let f: fn(&str, &str) -> f64 = match algo {
        "jaro_winkler" => jaro_winkler,
        _ => levenshtein_similarity,
    };
    candidates
        .par_iter()
        .enumerate()
        .map(|(i, c)| (i, f(query, c)))
        .collect()
}

/// Return the top-`k` candidates ordered by descending score.
pub fn top_k_candidates(
    query: &str,
    candidates: &[String],
    algo: &str,
    k: usize,
) -> Vec<(usize, f64)> {
    let mut scored = score_candidates(query, candidates, algo);
    scored.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
    scored.truncate(k);
    scored
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn levenshtein_smoke() {
        assert_eq!(levenshtein("kitten", "sitting"), 3);
    }

    #[test]
    fn jaro_winkler_smoke() {
        assert!(jaro_winkler("MARTHA", "MARHTA") > 0.9);
    }

    #[test]
    fn top_k_smoke() {
        let cands = vec!["apple".into(), "ample".into(), "snake".into()];
        let top = top_k_candidates("apple", &cands, "jaro_winkler", 2);
        assert_eq!(top.len(), 2);
        assert_eq!(top[0].0, 0);
    }
}
