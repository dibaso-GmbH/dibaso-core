//! Fuzzy string matching over `strsim`, with parallel candidate scoring.

use rayon::prelude::*;
pub use strsim::{jaro_winkler, levenshtein, normalized_levenshtein};

/// `(index, score)` per candidate in input order; `algo` is `jaro_winkler`, anything else scores normalised Levenshtein.
pub fn score_candidates(query: &str, candidates: &[String], algo: &str) -> Vec<(usize, f64)> {
    let score: fn(&str, &str) -> f64 = match algo {
        "jaro_winkler" => jaro_winkler,
        _ => normalized_levenshtein,
    };
    candidates
        .par_iter()
        .map(|c| score(query, c))
        .enumerate()
        .collect()
}

pub fn top_k_candidates(
    query: &str,
    candidates: &[String],
    algo: &str,
    k: usize,
) -> Vec<(usize, f64)> {
    let mut scored = score_candidates(query, candidates, algo);
    scored.sort_by(|a, b| b.1.total_cmp(&a.1));
    scored.truncate(k);
    scored
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ranks_best_candidates_first() {
        assert_eq!(levenshtein("kitten", "sitting"), 3);
        assert!(jaro_winkler("MARTHA", "MARHTA") > 0.9);
        let candidates = ["apple", "snake", "ample"].map(String::from);
        let top: Vec<usize> = top_k_candidates("apple", &candidates, "levenshtein", 2)
            .iter()
            .map(|s| s.0)
            .collect();
        assert_eq!(top, [0, 2]);
    }
}
